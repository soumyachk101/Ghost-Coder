"""
Ghost-Coder — FastAPI Backend
All routes, ChromaDB integration, and model interfaces.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional, List, Any
import chromadb
import uuid
import json
import time
import logging

from sentence_transformers import SentenceTransformer
from pydantic import BaseModel

# Internal module imports
from pipeline.text_embedder import TextEmbedder
from pipeline.chroma_client import ChromaMemoryClient
from ingestor.screenshot_trigger import capture_screenshot
from ingestor.log_watcher import start_log_watcher
from search.keyword_search import BM25Index
from search.hybrid_ranker import reciprocal_rank_fusion
from fixit.ollama_client import stream_fixit_reasoning

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ghost-coder")

# ── Globals ──────────────────────────────────────────────────────────
memory_client: Optional[ChromaMemoryClient] = None
embedder: Optional[TextEmbedder] = None
bm25_index: Optional[BM25Index] = None
log_observer: Optional[Any] = None

CHROMA_PATH = Path.home() / ".ghost_coder" / "chroma"
LOG_FILE = Path.home() / ".ghost_logs" / "session.log"
BM25_PATH = Path.home() / ".ghost_coder" / "bm25_index.pkl"
CONFIG_PATH = Path.home() / ".ghost_coder" / "config.json"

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

class SearchRequest(BaseModel):
    query: str
    top_k: int = 3
    filters: Optional[dict] = None

class FixItRequest(BaseModel):
    command: str
    exit_code: int
    error_output: str

# ── Lifespan ──────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global embedder, memory_client, log_observer, bm25_index
    logger.info("🚀 Starting Ghost-Coder Backend...")
    
    # Ensure directories exist
    CHROMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not LOG_FILE.exists():
        LOG_FILE.touch()
    
    # Initialize components
    try:
        logger.info("Initializing ChromaDB...")
        memory_client = ChromaMemoryClient(CHROMA_PATH)
        
        logger.info("Loading embedding model (all-MiniLM-L6-v2)...")
        embedder = TextEmbedder()
        
        logger.info("Initializing BM25 index...")
        bm25_index = BM25Index(BM25_PATH)
        
        # Sync BM25 if empty but Chroma has data
        # TODO: Add sync logic if needed
        
        # Start Log Watcher
        logger.info("Starting Log Watcher...")
        log_observer = start_log_watcher(LOG_FILE, "http://127.0.0.1:8000")
        
        logger.info("✅ Core components loaded.")
    except Exception as e:
        logger.error(f"❌ Initialization failed: {e}")
        
    yield
    if log_observer:
        log_observer.stop()
        log_observer.join()
    logger.info("Stopping Ghost-Coder Backend...")

app = FastAPI(title="Ghost-Coder API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve Frontend
frontend_path = Path(__file__).parent.parent / "frontend"
app.mount("/dashboard", StaticFiles(directory=str(frontend_path), html=True), name="frontend")

@app.get("/")
async def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard/index.html")

# ── Routes ───────────────────────────────────────────────────────────

@app.get("/memories")
async def list_memories(limit: int = 50):
    if not memory_client:
        raise HTTPException(status_code=503, detail="Backend services not ready")
    
    # Get all memories, sorted by timestamp (requires metadata filtering or manual sort)
    # Chroma doesn't support global sort easily, so we fetch recent and sort in Python
    results = memory_client.collection.get(
        limit=limit,
        include=['documents', 'metadatas']
    )
    
    formatted = []
    for i in range(len(results['ids'])):
        formatted.append({
            "id": results['ids'][i],
            "command": results['documents'][i],
            "metadata": results['metadatas'][i]
        })
    
    # Sort by timestamp descending
    formatted.sort(key=lambda x: x['metadata'].get('timestamp', ''), reverse=True)
    
    return {"results": formatted}

@app.delete("/settings/purge")
async def purge_memories():
    if not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")
    
    try:
        memory_client.collection.delete(where={})
        bm25_index.clear()
        return {"status": "success", "message": "All memories purged."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "embedder_loaded": embedder is not None,
        "chroma_loaded": memory_client is not None,
        "bm25_loaded": bm25_index is not None,
        "device": embedder.device if embedder else None
    }

@app.post("/ingest/log")
async def ingest_log(entry: LogEntry, background_tasks: BackgroundTasks):
    logger.info(f"Ingesting command: {entry.command}")
    
    if not embedder or not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")

    def process_entry():
        try:
            mem_id = str(uuid.uuid4())
            vector = embedder.embed(entry.command)
            
            # Add to Chroma
            memory_client.add_memory(
                doc_id=mem_id,
                text=entry.command,
                embedding=vector,
                metadata={
                    "timestamp": entry.timestamp,
                    "command": entry.command,
                    "exit_code": entry.exit_code,
                    "cwd": entry.cwd,
                    "session_id": entry.session_id,
                    "modality": "text"
                }
            )
            
            # Add to BM25
            bm25_index.add(mem_id, entry.command)
            
        except Exception as e:
            logger.error(f"Failed to process ingestion: {e}")

    background_tasks.add_task(process_entry)
    return {"status": "queued"}

@app.post("/search")
async def search(req: SearchRequest):
    if not embedder or not memory_client or not bm25_index:
        raise HTTPException(status_code=503, detail="Backend services not ready")
        
    logger.info(f"🔍 Hybrid search for: {req.query}")
    
    # 1. Vector Search
    query_vector = embedder.embed(req.query)
    vector_results = memory_client.query_memories([query_vector], n_results=20)
    
    v_list = []
    if vector_results and vector_results['ids']:
        v_list = list(zip(vector_results['ids'][0], vector_results['distances'][0]))
        
    # 2. Keyword Search
    k_list = bm25_index.search(req.query, top_k=20)
    
    # 3. RRF Fusion
    fused_ids = reciprocal_rank_fusion(v_list, k_list)
    
    # 4. Fetch full metadata for top_k results
    top_ids = [fid for fid, score in fused_ids[:req.top_k]]
    
    # ChromaDB fetch by IDs
    final_results = []
    if top_ids:
        records = memory_client.collection.get(ids=top_ids)
        # Re-order to match fused rank
        for tid in top_ids:
            idx = records['ids'].index(tid)
            final_results.append({
                "id": tid,
                "command": records['documents'][idx],
                "metadata": records['metadatas'][idx],
                "score": next(s for i, s in fused_ids if i == tid)
            })
            
    return {
        "query": req.query,
        "results": final_results,
        "count": len(final_results)
    }

from ingestor.vision_agent import describe_error_screenshot

@app.post("/ingest/error")
async def ingest_error(trigger: ErrorTrigger, background_tasks: BackgroundTasks):
    logger.info(f"🚨 Error detected: {trigger.command} (exit: {trigger.exit_code})")
    
    # Capture screenshot immediately
    screenshot_path = capture_screenshot(label="error")
    
    async def process_vision():
        if screenshot_path:
            description = await describe_error_screenshot(Path(screenshot_path))
            logger.info(f"Vision analysis: {description}")
            # TODO: Store description in memory or trigger notification
    
    background_tasks.add_task(process_vision)
    
    return {"status": "captured", "screenshot": str(screenshot_path) if screenshot_path else None}

@app.post("/fixit/stream")
async def fixit_stream(req: FixItRequest):
    return StreamingResponse(
        stream_fixit_reasoning(req.command, req.exit_code, req.error_output),
        media_type="text/event-stream"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
