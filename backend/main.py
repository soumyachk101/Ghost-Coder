"""
Ghost-Coder — FastAPI Backend
All routes, ChromaDB integration, and model interfaces.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional, Any
import uuid
import time
import logging

from pydantic import BaseModel

from pipeline.text_embedder import TextEmbedder
from pipeline.chroma_client import ChromaMemoryClient
from pipeline.audio_transcriber import transcribe_audio
from ingestor.screenshot_trigger import capture_screenshot
from ingestor.log_watcher import start_log_watcher
from ingestor.queue_processor import start_queue_processor
from ingestor.audio_recorder import AudioRecorder
from ingestor.vision_agent import describe_error_screenshot
from search.keyword_search import BM25Index
from search.hybrid_ranker import reciprocal_rank_fusion
from fixit.ollama_client import stream_fixit_reasoning
from fixit.context_retriever import fetch_past_successes
from fixit.prompt_builder import build_fixit_prompt
from config import CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ghost-coder")

# ── Globals ──────────────────────────────────────────────────────────
memory_client: Optional[ChromaMemoryClient] = None
embedder: Optional[TextEmbedder] = None
bm25_index: Optional[BM25Index] = None
audio_recorder: AudioRecorder = AudioRecorder()
log_observer: Optional[Any] = None
queue_observer: Optional[Any] = None

CHROMA_PATH = Path(CONFIG["chroma_path"])
LOG_FILE = Path(CONFIG["log_file"])
BM25_PATH = Path(CONFIG["bm25_path"])

# ── Request/Response Models ───────────────────────────────────────────
class LogEntry(BaseModel):
    timestamp: str
    command: str
    exit_code: int
    cwd: str
    duration_ms: int
    session_id: str
    output_preview: Optional[str] = None


class ErrorTrigger(BaseModel):
    command: str
    exit_code: int
    cwd: str
    error_output: Optional[str] = None


class SearchRequest(BaseModel):
    query: str
    top_k: int = 3
    filters: Optional[dict] = None


class FixItRequest(BaseModel):
    command: str
    exit_code: int
    error_output: str
    cwd: Optional[str] = ""


# ── Lifespan ──────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global embedder, memory_client, log_observer, bm25_index, queue_observer
    logger.info("🚀 Starting Ghost-Coder Backend...")

    CHROMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not LOG_FILE.exists():
        LOG_FILE.touch()

    try:
        logger.info("Initializing ChromaDB...")
        memory_client = ChromaMemoryClient(CHROMA_PATH)

        logger.info("Loading embedding model (all-MiniLM-L6-v2)...")
        embedder = TextEmbedder()

        logger.info("Initializing BM25 index...")
        bm25_index = BM25Index(BM25_PATH)

        logger.info("Starting Log Watcher...")
        log_observer = start_log_watcher(LOG_FILE, "http://127.0.0.1:8000")

        logger.info("Starting Queue Processor...")
        queue_observer = start_queue_processor("http://127.0.0.1:8000")

        logger.info("✅ Core components loaded.")
    except Exception as e:
        logger.error(f"❌ Initialization failed: {e}")

    yield

    if log_observer:
        log_observer.stop()
        log_observer.join()
    if queue_observer:
        queue_observer.stop()
        queue_observer.join()
    logger.info("Stopping Ghost-Coder Backend...")


app = FastAPI(title="Ghost-Coder API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"name": "Ghost-Coder API", "version": "1.0.0", "dashboard": "http://localhost:3000"}


# ── Health & Stats ───────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "embedder_loaded": embedder is not None,
        "chroma_loaded": memory_client is not None,
        "bm25_loaded": bm25_index is not None,
        "audio_recording": audio_recorder.is_recording,
        "device": embedder.device if embedder else None,
        "memories": memory_client.collection.count() if memory_client else 0,
    }


@app.get("/stats")
async def stats():
    if not memory_client:
        raise HTTPException(status_code=503, detail="Backend services not ready")
    total = memory_client.collection.count()
    modality_counts = {"text": 0, "image": 0, "audio": 0, "hybrid": 0}
    try:
        all_records = memory_client.collection.get(include=["metadatas"])
        for md in all_records.get("metadatas", []) or []:
            m = (md or {}).get("modality", "text")
            modality_counts[m] = modality_counts.get(m, 0) + 1
    except Exception as e:
        logger.error(f"Stats failed: {e}")
    return {
        "total_memories": total,
        "modalities": modality_counts,
        "chroma_path": str(CHROMA_PATH),
        "bm25_documents": len(bm25_index.doc_ids) if bm25_index else 0,
    }


# ── Memories ────────────────────────────────────────────────────────
@app.get("/memories")
async def list_memories(limit: int = 50):
    if not memory_client:
        raise HTTPException(status_code=503, detail="Backend services not ready")

    results = memory_client.collection.get(
        limit=limit,
        include=["documents", "metadatas"],
    )

    formatted = []
    for i in range(len(results["ids"])):
        formatted.append({
            "id": results["ids"][i],
            "command": results["documents"][i],
            "metadata": results["metadatas"][i] or {},
        })

    formatted.sort(key=lambda x: x["metadata"].get("timestamp", ""), reverse=True)
    return {"results": formatted, "count": len(formatted)}


@app.delete("/settings/purge")
async def purge_memories():
    if not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")
    try:
        memory_client.purge_all()
        bm25_index.clear()
        return {"status": "success", "message": "All memories purged."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Ingest ──────────────────────────────────────────────────────────
@app.post("/ingest/log")
async def ingest_log(entry: LogEntry, background_tasks: BackgroundTasks):
    if not embedder or not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")

    def process_entry():
        try:
            mem_id = str(uuid.uuid4())
            text = entry.command
            if entry.output_preview:
                text = f"{entry.command}\n{entry.output_preview}"
            vector = embedder.embed(text)
            memory_client.add_memory(
                doc_id=mem_id,
                text=text,
                embedding=vector,
                metadata={
                    "timestamp": entry.timestamp,
                    "command": entry.command,
                    "exit_code": entry.exit_code,
                    "cwd": entry.cwd,
                    "duration_ms": entry.duration_ms,
                    "session_id": entry.session_id,
                    "modality": "text",
                },
            )
            bm25_index.add(mem_id, text)
        except Exception as e:
            logger.error(f"Failed to process ingestion: {e}")

    background_tasks.add_task(process_entry)
    return {"status": "queued"}


@app.post("/ingest/error")
async def ingest_error(trigger: ErrorTrigger, background_tasks: BackgroundTasks):
    logger.info(f"🚨 Error: {trigger.command} (exit={trigger.exit_code})")
    screenshot_path = capture_screenshot(label="error")

    async def process_vision():
        if not screenshot_path or not embedder or not memory_client or not bm25_index:
            return
        try:
            description = await describe_error_screenshot(Path(screenshot_path))
            text = (
                f"Command: {trigger.command}\n"
                f"Directory: {trigger.cwd}\n"
                f"Exit: {trigger.exit_code}\n"
                f"Error: {trigger.error_output or ''}\n"
                f"Screen: {description}"
            )
            mem_id = str(uuid.uuid4())
            vector = embedder.embed(text)
            from datetime import datetime, timezone
            memory_client.add_memory(
                doc_id=mem_id,
                text=text,
                embedding=vector,
                metadata={
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "command": trigger.command,
                    "exit_code": trigger.exit_code,
                    "cwd": trigger.cwd,
                    "modality": "hybrid",
                    "screenshot_path": str(screenshot_path),
                    "image_description": description,
                },
            )
            bm25_index.add(mem_id, text)
        except Exception as e:
            logger.error(f"Error processing failed: {e}")

    background_tasks.add_task(process_vision)
    return {"status": "captured", "screenshot": str(screenshot_path) if screenshot_path else None}


# ── Audio ────────────────────────────────────────────────────────────
@app.post("/audio/start")
async def audio_start():
    try:
        path = audio_recorder.start()
        return {"status": "recording", "path": str(path)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/audio/stop")
async def audio_stop(background_tasks: BackgroundTasks):
    try:
        audio_path = audio_recorder.stop()
        if not audio_path:
            return {"status": "no_recording"}

        def process_audio():
            try:
                transcript = transcribe_audio(str(audio_path))
                if not transcript:
                    return
                if not embedder or not memory_client or not bm25_index:
                    return
                mem_id = str(uuid.uuid4())
                vector = embedder.embed(transcript)
                from datetime import datetime, timezone
                memory_client.add_memory(
                    doc_id=mem_id,
                    text=transcript,
                    embedding=vector,
                    metadata={
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "modality": "audio",
                        "audio_path": str(audio_path),
                        "audio_transcript": transcript,
                    },
                )
                bm25_index.add(mem_id, transcript)

                # Optional: delete audio after transcription
                try:
                    Path(audio_path).unlink()
                except Exception:
                    pass
            except Exception as e:
                logger.error(f"Audio processing failed: {e}")

        background_tasks.add_task(process_audio)
        return {"status": "processing", "path": str(audio_path)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Search ───────────────────────────────────────────────────────────
@app.post("/search")
async def search(req: SearchRequest):
    if not embedder or not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")

    start = time.time()
    logger.info(f"🔍 Hybrid search: {req.query}")

    query_vector = embedder.embed(req.query)
    vector_results = memory_client.query_memories([query_vector], n_results=20)

    v_list = []
    if vector_results and vector_results.get("ids"):
        v_list = list(zip(vector_results["ids"][0], vector_results["distances"][0]))

    k_list = bm25_index.search(req.query, top_k=20)
    fused = reciprocal_rank_fusion(v_list, k_list)

    top = fused[: req.top_k]
    top_ids = [fid for fid, _ in top]
    score_map = dict(top)

    final_results = []
    if top_ids:
        records = memory_client.collection.get(ids=top_ids)
        for tid in top_ids:
            try:
                idx = records["ids"].index(tid)
            except ValueError:
                continue
            final_results.append({
                "id": tid,
                "command": records["documents"][idx],
                "metadata": records["metadatas"][idx] or {},
                "score": score_map.get(tid, 0.0),
            })

    return {
        "query": req.query,
        "results": final_results,
        "count": len(final_results),
        "total_memories": memory_client.collection.count(),
        "query_time_ms": int((time.time() - start) * 1000),
    }


# ── Screenshots ─────────────────────────────────────────────────────
@app.get("/screenshots/{filename}")
async def get_screenshot(filename: str):
    screenshot_dir = Path(CONFIG["screenshot_dir"])
    file_path = (screenshot_dir / filename).resolve()
    if not str(file_path).startswith(str(screenshot_dir.resolve())):
        raise HTTPException(status_code=400, detail="Invalid path")
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Screenshot not found")
    return FileResponse(str(file_path), media_type="image/png")


# ── Fix-It (SSE stream) ──────────────────────────────────────────────
@app.post("/fixit/stream")
async def fixit_stream(req: FixItRequest):
    past_successes = []
    if embedder and memory_client:
        try:
            qv = embedder.embed(f"{req.command} {req.error_output}")
            past_successes = fetch_past_successes(memory_client, qv, top_k=3)
        except Exception as e:
            logger.error(f"Fix-It context retrieval failed: {e}")

    prompt = build_fixit_prompt(
        command=req.command,
        exit_code=req.exit_code,
        error_output=req.error_output,
        cwd=req.cwd or "",
        past_successes=past_successes,
    )

    return StreamingResponse(
        stream_fixit_reasoning(prompt),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
