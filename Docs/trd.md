# Ghost-Coder — Technical Requirements Document (TRD)

**Version:** 1.0.0  
**Status:** Draft  
**Author:** Ghost-Coder Engineering  
**Last Updated:** 2026-05-06  
**Depends On:** PRD v1.0.0

---

## Table of Contents

1. [Technical Overview](#1-technical-overview)
2. [System Requirements](#2-system-requirements)
3. [Directory Structure](#3-directory-structure)
4. [Module 1 — The Ingestor](#4-module-1--the-ingestor)
5. [Module 2 — Embedding Pipeline (FastAPI)](#5-module-2--embedding-pipeline-fastapi)
6. [Module 3 — Semantic Search API](#6-module-3--semantic-search-api)
7. [Module 4 — Fix-It Engine](#7-module-4--fix-it-engine)
8. [Module 5 — Next.js Dashboard](#8-module-5--nextjs-dashboard)
9. [Data Models](#9-data-models)
10. [API Reference](#10-api-reference)
11. [Configuration Reference](#11-configuration-reference)
12. [Dependency Manifest](#12-dependency-manifest)
13. [Initial Codebase](#13-initial-codebase)

---

## 1. Technical Overview

Ghost-Coder is a local-first, multimodal semantic retrieval system composed of five tightly integrated modules:

```
┌─────────────────────────────────────────────────────────────────────┐
│                        GHOST-CODER SYSTEM                           │
│                                                                     │
│  ┌──────────┐    ┌────────────────┐    ┌───────────────────────┐   │
│  │ INGESTOR │───▶│ EMBED PIPELINE │───▶│      CHROMADB         │   │
│  │  (Zsh +  │    │  (FastAPI)     │    │   (Local Vector DB)   │   │
│  │  Python) │    │                │    │                       │   │
│  └──────────┘    └────────────────┘    └──────────┬────────────┘   │
│       │                │                          │                │
│   Log File         Ollama API                Search API            │
│  Screenshots       (Local)                  /search  /fixit        │
│   Audio .wav           │                          │                │
│                   ┌────┴──────┐         ┌─────────▼──────────┐    │
│                   │  MODELS   │         │   NEXT.JS DASHBOARD │    │
│                   │ moondream │         │   (Port 3000)       │    │
│                   │ deepseek  │         │                     │    │
│                   │  whisper  │         └────────────────────┘    │
│                   └───────────┘                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Communication Protocol

- **Ingestor → FastAPI:** File-based queue (`~/.ghost_logs/queue/`) + HTTP POST
- **FastAPI → ChromaDB:** Python client (`chromadb`)
- **FastAPI → Ollama:** HTTP POST to `localhost:11434`
- **FastAPI → Whisper:** Direct Python API (`whisper.load_model()`)
- **Next.js → FastAPI:** REST over `localhost:8000`
- **All communication:** localhost only. Zero external network calls.

---

## 2. System Requirements

### 2.1 Hardware

| Component | Minimum | Recommended |
|---|---|---|
| CPU | Apple M1 | Apple M2 Pro / M3 |
| RAM | 8 GB | 16 GB+ |
| Storage | 10 GB free | 50 GB free |
| macOS | Ventura 13.0 | Sonoma 14.0+ |

### 2.2 Software Prerequisites

| Tool | Version | Purpose | Install |
|---|---|---|---|
| Python | 3.11+ | Backend runtime | `brew install python@3.11` |
| Node.js | 20 LTS | Next.js frontend | `brew install node` |
| Ollama | 0.3.0+ | Local LLM runtime | `brew install ollama` |
| Homebrew | Latest | Package manager | `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` |
| Zsh | 5.9+ | Shell (default on macOS) | Pre-installed |
| ffmpeg | 6.0+ | Audio processing | `brew install ffmpeg` |

### 2.3 Ollama Models Required

```bash
ollama pull deepseek-coder-v2      # 8.9 GB — Code reasoning + Fix-It
ollama pull moondream               # 1.7 GB — Image-to-text
```

---

## 3. Directory Structure

```
ghost-coder/
├── README.md
├── SETUP.sh                         # One-click setup script
│
├── backend/                         # FastAPI Python backend
│   ├── main.py                      # FastAPI entrypoint
│   ├── config.py                    # Centralized config
│   ├── requirements.txt
│   │
│   ├── ingestor/
│   │   ├── __init__.py
│   │   ├── log_watcher.py           # Watches ~/.ghost_logs/session.log
│   │   ├── screenshot_trigger.py    # macOS screencapture wrapper
│   │   ├── audio_recorder.py        # PyAudio recording utility
│   │   └── queue_processor.py       # Processes ingestion queue
│   │
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── text_embedder.py         # sentence-transformers pipeline
│   │   ├── image_processor.py       # moondream via Ollama
│   │   ├── audio_transcriber.py     # Whisper transcription
│   │   └── chroma_client.py         # ChromaDB CRUD operations
│   │
│   ├── search/
│   │   ├── __init__.py
│   │   ├── vector_search.py         # ChromaDB cosine similarity
│   │   ├── keyword_search.py        # BM25 implementation
│   │   ├── hybrid_ranker.py         # RRF fusion logic
│   │   └── explainer.py             # Result explanation generator
│   │
│   └── fixit/
│       ├── __init__.py
│       ├── context_retriever.py     # Fetches past successful commands
│       ├── prompt_builder.py        # Assembles few-shot prompt
│       └── ollama_client.py         # deepseek-coder-v2 interface
│
├── frontend/                        # Next.js 14 App Router
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   │
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx                 # Main dashboard (timeline view)
│   │   ├── search/
│   │   │   └── page.tsx             # Spotlight-style search
│   │   └── settings/
│   │       └── page.tsx             # Configuration + purge
│   │
│   ├── components/
│   │   ├── SearchBar.tsx            # Spotlight command bar
│   │   ├── ResultCard.tsx           # Memory fragment card
│   │   ├── TimelineView.tsx         # Chronological command view
│   │   ├── FixItModal.tsx           # Fix-It response modal
│   │   ├── ScreenshotThumb.tsx      # Screenshot preview
│   │   └── AudioPlayer.tsx          # In-line audio playback
│   │
│   └── lib/
│       ├── api.ts                   # FastAPI client wrapper
│       └── types.ts                 # TypeScript type definitions
│
├── zsh/
│   └── ghost_logger.zsh             # .zshrc plugin
│
├── scripts/
│   ├── install_models.sh            # Pull Ollama models
│   ├── setup_dirs.sh                # Create ~/.ghost_logs structure
│   └── purge.sh                     # Full data wipe
│
└── docs/
    ├── PRD.md
    ├── TRD.md
    ├── UIUX.md
    ├── AI_INSTRUCTIONS.md
    └── SYSTEM_DESIGN.md
```

---

## 4. Module 1 — The Ingestor

### 4.1 Zsh Logger (`ghost_logger.zsh`)

The Zsh precmd/preexec hooks capture every command with full context.

**Log Format (JSONL — one entry per line):**

```json
{
  "timestamp": "2026-05-06T14:32:11+05:30",
  "command": "docker-compose up --build",
  "exit_code": 1,
  "cwd": "/Users/arjun/projects/myapp",
  "duration_ms": 3421,
  "output_preview": "Error response from daemon: network ghost_default not found",
  "session_id": "abc123def456",
  "shell": "zsh",
  "host": "Arjuns-MacBook-Pro"
}
```

**Implementation (`~/.zshrc` additions):**

```zsh
# ─── Ghost-Coder Logger ────────────────────────────────────────────
GHOST_LOG_DIR="$HOME/.ghost_logs"
GHOST_LOG_FILE="$GHOST_LOG_DIR/session.log"
GHOST_SESSION_ID=$(uuidgen | tr '[:upper:]' '[:lower:]' | cut -c1-12)
GHOST_CMD_START=0

# Exclusion patterns — commands matching these are NOT logged
GHOST_EXCLUDE_PATTERNS=(
  "password" "passwd" "secret" "token" "api_key"
  "export.*KEY" "export.*SECRET" "export.*TOKEN"
  "ssh-add" "gpg" "keychain"
)

ghost_should_exclude() {
  local cmd="$1"
  for pattern in "${GHOST_EXCLUDE_PATTERNS[@]}"; do
    if echo "$cmd" | grep -qiE "$pattern"; then
      return 0  # Should exclude
    fi
  done
  return 1  # Safe to log
}

ghost_preexec() {
  GHOST_CMD_START=$EPOCHREALTIME
  GHOST_CURRENT_CMD="$1"
}

ghost_precmd() {
  local exit_code=$?
  local cmd="${GHOST_CURRENT_CMD:-}"
  [[ -z "$cmd" ]] && return

  ghost_should_exclude "$cmd" && return

  local duration_ms=$(( (EPOCHREALTIME - GHOST_CMD_START) * 1000 ))
  local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%S%z")

  local entry=$(python3 -c "
import json, sys
print(json.dumps({
  'timestamp': '$timestamp',
  'command': '''$cmd''',
  'exit_code': $exit_code,
  'cwd': '$(pwd)',
  'duration_ms': ${duration_ms%.*},
  'session_id': '$GHOST_SESSION_ID',
  'shell': 'zsh',
  'host': '$(hostname -s)'
}))
")
  echo "$entry" >> "$GHOST_LOG_FILE"

  # Trigger background ingestor check
  [[ $exit_code -ne 0 ]] && ghost_trigger_error "$cmd" "$exit_code" &!
}

ghost_trigger_error() {
  local cmd="$1"
  local code="$2"
  curl -s -X POST "http://localhost:8000/ingest/error" \
    -H "Content-Type: application/json" \
    -d "{\"command\":\"$cmd\",\"exit_code\":$code,\"cwd\":\"$(pwd)\"}" \
    > /dev/null 2>&1
}

# Quick audio note commands
ghost() {
  case "$1" in
    record) curl -s -X POST "http://localhost:8000/audio/start" > /dev/null && echo "🎙 Recording... (ghost stop to finish)" ;;
    stop)   curl -s -X POST "http://localhost:8000/audio/stop"  > /dev/null && echo "✅ Recording saved and queued." ;;
    search) open "http://localhost:3000/search" ;;
    purge)  bash "$HOME/.ghost_coder/scripts/purge.sh" ;;
    status) curl -s "http://localhost:8000/health" | python3 -m json.tool ;;
    *)      echo "Usage: ghost [record|stop|search|purge|status]" ;;
  esac
}

autoload -Uz add-zsh-hook
add-zsh-hook preexec ghost_preexec
add-zsh-hook precmd ghost_precmd
mkdir -p "$GHOST_LOG_DIR/screenshots" "$GHOST_LOG_DIR/audio" "$GHOST_LOG_DIR/queue"
# ─── End Ghost-Coder Logger ────────────────────────────────────────
```

### 4.2 Log Watcher (`log_watcher.py`)

- Uses `watchdog` library to monitor `session.log` for new entries
- Detects error entries (`exit_code != 0` OR keyword match in output)
- Dispatches to screenshot trigger and queue processor

### 4.3 Screenshot Trigger (`screenshot_trigger.py`)

```python
import subprocess
from pathlib import Path
from datetime import datetime

def capture_screenshot(label: str = "error") -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path.home() / ".ghost_logs" / "screenshots" / f"{timestamp}_{label}.png"
    subprocess.run([
        "screencapture",
        "-x",           # No sound
        "-t", "png",    # PNG format
        str(output_path)
    ], check=True)
    return output_path
```

### 4.4 Audio Recorder (`audio_recorder.py`)

- Uses `sounddevice` + `soundfile` for recording to WAV
- Saves to `~/.ghost_logs/audio/TIMESTAMP.wav`
- Triggered via `ghost record` / `ghost stop` shell commands
- Auto-queues for Whisper transcription after stop

---

## 5. Module 2 — Embedding Pipeline (FastAPI)

### 5.1 FastAPI Main (`main.py`)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import chromadb
from sentence_transformers import SentenceTransformer

# ── Globals ──────────────────────────────────────────────────────────
chroma_client: chromadb.ClientAPI = None
collection: chromadb.Collection = None
embedder: SentenceTransformer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global chroma_client, collection, embedder
    # Initialize ChromaDB
    chroma_client = chromadb.PersistentClient(
        path=str(Path.home() / ".ghost_coder" / "chroma")
    )
    collection = chroma_client.get_or_create_collection(
        name="ghost_memories",
        metadata={"hnsw:space": "cosine"}
    )
    # Load embedding model (cached to disk after first run)
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    yield
    # Cleanup on shutdown (none needed for local)

app = FastAPI(title="Ghost-Coder API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 5.2 ChromaDB Collection Schema

| Field | Type | Description |
|---|---|---|
| `id` | string (UUID) | Unique memory ID |
| `embedding` | float[] (384-dim) | `all-MiniLM-L6-v2` vector |
| `document` | string | Text content for retrieval |
| `metadata.timestamp` | ISO8601 string | When it happened |
| `metadata.command` | string | The terminal command |
| `metadata.exit_code` | int | 0 = success, non-zero = error |
| `metadata.cwd` | string | Working directory |
| `metadata.modality` | enum | `text`, `image`, `audio`, `hybrid` |
| `metadata.session_id` | string | Groups commands in a session |
| `metadata.screenshot_path` | string or null | Path to PNG |
| `metadata.audio_path` | string or null | Path to WAV |
| `metadata.audio_transcript` | string or null | Whisper output |
| `metadata.image_description` | string or null | moondream output |

---

## 6. Module 3 — Semantic Search API

### 6.1 Hybrid Search Architecture

```
User Query (natural language)
         │
         ▼
┌─────────────────┐    ┌─────────────────────┐
│  Vector Search  │    │   BM25 Keyword       │
│  (ChromaDB      │    │   (rank-bm25 lib)    │
│   cosine sim)   │    │                      │
└────────┬────────┘    └──────────┬───────────┘
         │                        │
         └──────────┬─────────────┘
                    ▼
          ┌──────────────────┐
          │  RRF Fusion      │
          │  score = Σ 1/(k+r)│
          │  k=60 (default)  │
          └────────┬─────────┘
                   ▼
          ┌──────────────────┐
          │  Result Ranker   │
          │  + Explainer     │
          └────────┬─────────┘
                   ▼
             Top-K Results
```

### 6.2 Search Endpoint Specification

```
POST /search
Content-Type: application/json

Request:
{
  "query": "docker network error from last week",
  "top_k": 3,
  "filters": {
    "date_from": "2026-04-29",
    "date_to": "2026-05-06",
    "modality": ["text", "image"],
    "exit_code": null,
    "directory": null
  }
}

Response:
{
  "query": "docker network error from last week",
  "results": [
    {
      "id": "mem_abc123",
      "rank": 1,
      "score": 0.921,
      "vector_score": 0.943,
      "keyword_score": 0.712,
      "text_snippet": "docker-compose up --build\nError: network ghost_default not found",
      "command": "docker-compose up --build",
      "exit_code": 1,
      "timestamp": "2026-04-30T09:14:22+05:30",
      "cwd": "/Users/arjun/projects/myapp",
      "modality": "hybrid",
      "screenshot_path": "/Users/arjun/.ghost_logs/screenshots/20260430_091422_error.png",
      "audio_transcript": null,
      "image_description": "Terminal window showing docker-compose error: network ghost_default not found",
      "explanation": "High semantic match: both mention Docker network errors. Screenshot captured at error time.",
      "session_id": "abc123def456"
    }
  ],
  "total_memories": 1847,
  "query_time_ms": 187
}
```

---

## 7. Module 4 — Fix-It Engine

### 7.1 Prompt Architecture

The Fix-It engine builds a structured prompt for `deepseek-coder-v2`:

```
[SYSTEM]
You are Ghost-Coder's Fix-It engine. You help developers solve terminal errors
by analyzing the error and referencing their past successful commands.
Rules:
- Suggest only commands that will work on macOS (zsh)
- Reference past successful commands when relevant
- Be concise; developers are experienced
- If uncertain, say so explicitly
- Never suggest cloud services or external dependencies

[CONTEXT — Past Successful Commands (semantically similar)]
1. [2026-04-28 14:22] docker network create ghost_default → exit 0
2. [2026-04-29 09:11] docker-compose down && docker-compose up → exit 0

[CURRENT ERROR]
Command: docker-compose up --build
Exit Code: 1
Directory: /Users/arjun/projects/myapp
Error Output:
Error response from daemon: network ghost_default not found

[TASK]
Provide:
1. Root cause (1 sentence)
2. Fix command(s) (runnable)
3. Prevention tip (optional)
```

### 7.2 Fix-It Response Model

```typescript
interface FixItResponse {
  error_summary: string;
  root_cause: string;
  fix_steps: Array<{
    step: number;
    command: string;
    explanation: string;
  }>;
  prevention_tip: string | null;
  referenced_memories: string[];  // Memory IDs used as context
  confidence: "high" | "medium" | "low";
  model_used: string;
  inference_time_ms: number;
}
```

---

## 8. Module 5 — Next.js Dashboard

### 8.1 Tech Stack

| Layer | Technology | Version |
|---|---|---|
| Framework | Next.js App Router | 14.x |
| Language | TypeScript | 5.x |
| Styling | Tailwind CSS | 3.x |
| Animation | Framer Motion | 11.x |
| Icons | Lucide React | Latest |
| HTTP Client | Axios / fetch | Native |
| State | React Context + useState | Built-in |
| Fonts | Geist Mono + Geist Sans | Next.js built-in |

### 8.2 Page Routes

| Route | Component | Description |
|---|---|---|
| `/` | `TimelineView` | Main timeline of commands + screenshots |
| `/search` | `SearchPage` | Spotlight-style semantic search |
| `/settings` | `SettingsPage` | Config, stats, exclusions, purge |

### 8.3 Key Component Interfaces

```typescript
// lib/types.ts

export interface MemoryFragment {
  id: string;
  rank: number;
  score: number;
  vector_score: number;
  keyword_score: number;
  text_snippet: string;
  command: string;
  exit_code: number;
  timestamp: string;
  cwd: string;
  modality: "text" | "image" | "audio" | "hybrid";
  screenshot_path: string | null;
  audio_transcript: string | null;
  image_description: string | null;
  explanation: string;
  session_id: string;
}

export interface SearchResponse {
  query: string;
  results: MemoryFragment[];
  total_memories: number;
  query_time_ms: number;
}

export interface FixItResponse {
  error_summary: string;
  root_cause: string;
  fix_steps: FixStep[];
  prevention_tip: string | null;
  referenced_memories: string[];
  confidence: "high" | "medium" | "low";
  inference_time_ms: number;
}

export interface FixStep {
  step: number;
  command: string;
  explanation: string;
}
```

---

## 9. Data Models

### 9.1 Session Log Entry

```typescript
interface LogEntry {
  timestamp: string;        // ISO 8601
  command: string;          // Raw command string
  exit_code: number;        // Shell exit code
  cwd: string;              // Current working directory
  duration_ms: number;      // Command execution duration
  session_id: string;       // UUID per shell session
  shell: "zsh";
  host: string;             // hostname -s
  output_preview?: string;  // First 500 chars of stdout/stderr
}
```

### 9.2 ChromaDB Memory Document

```typescript
interface MemoryDocument {
  id: string;               // UUID
  document: string;         // Concatenated text for embedding
  embedding: number[];      // 384-dimensional float array
  metadata: {
    timestamp: string;
    command: string;
    exit_code: number;
    cwd: string;
    modality: "text" | "image" | "audio" | "hybrid";
    session_id: string;
    screenshot_path: string | null;
    audio_path: string | null;
    audio_transcript: string | null;
    image_description: string | null;
    raw_output: string | null;
  };
}
```

---

## 10. API Reference

### Full Endpoint List

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | System health + model status |
| POST | `/ingest/log` | Ingest a log entry |
| POST | `/ingest/error` | Trigger error pipeline (screenshot + embed) |
| POST | `/audio/start` | Start audio recording |
| POST | `/audio/stop` | Stop recording + transcribe |
| POST | `/search` | Semantic search |
| POST | `/fixit` | Fix-It engine |
| GET | `/memories` | List all memories (paginated) |
| DELETE | `/memories/{id}` | Delete specific memory |
| DELETE | `/memories` | Purge all memories |
| GET | `/stats` | ChromaDB stats + system info |
| GET | `/settings` | Get config |
| PUT | `/settings` | Update config |

---

## 11. Configuration Reference

**`~/.ghost_coder/config.json`**

```json
{
  "log_file": "~/.ghost_logs/session.log",
  "chroma_path": "~/.ghost_coder/chroma",
  "screenshot_dir": "~/.ghost_logs/screenshots",
  "audio_dir": "~/.ghost_logs/audio",
  "embedding_model": "all-MiniLM-L6-v2",
  "whisper_model": "tiny.en",
  "ollama_base_url": "http://localhost:11434",
  "fixit_model": "deepseek-coder-v2",
  "vision_model": "moondream",
  "search_top_k": 3,
  "rrf_k": 60,
  "auto_screenshot_on_error": true,
  "delete_audio_after_transcription": true,
  "max_output_preview_chars": 500,
  "exclusion_patterns": [
    "password", "passwd", "secret", "token",
    "api_key", "export.*KEY", "ssh-add", "gpg"
  ],
  "fastapi_port": 8000,
  "nextjs_port": 3000
}
```

---

## 12. Dependency Manifest

### Python (`backend/requirements.txt`)

```
fastapi==0.111.0
uvicorn[standard]==0.30.1
chromadb==0.5.0
sentence-transformers==3.0.1
openai-whisper==20231117
sounddevice==0.4.6
soundfile==0.12.1
watchdog==4.0.1
httpx==0.27.0
rank-bm25==0.2.2
pydantic==2.7.1
python-multipart==0.0.9
numpy==1.26.4
pillow==10.3.0
```

### Node.js (`frontend/package.json` — key deps)

```json
{
  "dependencies": {
    "next": "14.2.3",
    "react": "^18",
    "react-dom": "^18",
    "framer-motion": "^11.2.6",
    "lucide-react": "^0.383.0",
    "tailwindcss": "^3.4.3",
    "typescript": "^5",
    "axios": "^1.7.2",
    "clsx": "^2.1.1",
    "date-fns": "^3.6.0"
  }
}
```

---

## 13. Initial Codebase

### 13.1 FastAPI `main.py` (Complete Skeleton)

```python
"""
Ghost-Coder — FastAPI Backend
All routes, ChromaDB integration, and model interfaces.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
import chromadb
import uuid
import json
import time
import logging

from sentence_transformers import SentenceTransformer
from pydantic import BaseModel

from pipeline.text_embedder import embed_text
from pipeline.image_processor import describe_image
from pipeline.audio_transcriber import transcribe_audio
from pipeline.chroma_client import ChromaMemoryClient
from search.hybrid_ranker import hybrid_search
from fixit.prompt_builder import build_fixit_prompt
from fixit.ollama_client import query_ollama
from ingestor.screenshot_trigger import capture_screenshot
from ingestor.audio_recorder import AudioRecorder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ghost-coder")

# ── Globals ──────────────────────────────────────────────────────────
memory_client: ChromaMemoryClient = None
embedder: SentenceTransformer = None
audio_recorder: AudioRecorder = AudioRecorder()

CHROMA_PATH = Path.home() / ".ghost_coder" / "chroma"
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
    cwd: str

# ── Lifespan ─────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global memory_client, embedder
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    chroma = chromadb.PersistentClient(path=str(CHROMA_PATH))
    collection = chroma.get_or_create_collection(
        name="ghost_memories",
        metadata={"hnsw:space": "cosine"}
    )
    memory_client = ChromaMemoryClient(collection)
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("✅ Ghost-Coder API ready")
    yield

app = FastAPI(title="Ghost-Coder API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Health ────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "memories": memory_client.count(),
        "models": {
            "embedder": "all-MiniLM-L6-v2 (loaded)",
            "whisper": "tiny.en",
            "fixit": "deepseek-coder-v2 (via Ollama)",
            "vision": "moondream (via Ollama)"
        }
    }

# ── Ingest ────────────────────────────────────────────────────────────
@app.post("/ingest/log")
async def ingest_log(entry: LogEntry, background_tasks: BackgroundTasks):
    background_tasks.add_task(_embed_and_store_log, entry)
    return {"status": "queued", "id": str(uuid.uuid4())}

@app.post("/ingest/error")
async def ingest_error(trigger: ErrorTrigger, background_tasks: BackgroundTasks):
    screenshot_path = capture_screenshot(label="error")
    background_tasks.add_task(_process_error_with_screenshot, trigger, screenshot_path)
    return {"status": "capturing", "screenshot": str(screenshot_path)}

# ── Audio ─────────────────────────────────────────────────────────────
@app.post("/audio/start")
async def audio_start():
    path = audio_recorder.start()
    return {"status": "recording", "path": str(path)}

@app.post("/audio/stop")
async def audio_stop(background_tasks: BackgroundTasks):
    audio_path = audio_recorder.stop()
    background_tasks.add_task(_transcribe_and_store, audio_path)
    return {"status": "processing", "path": str(audio_path)}

# ── Search ────────────────────────────────────────────────────────────
@app.post("/search")
async def search(req: SearchRequest):
    start = time.time()
    query_vec = embedder.encode(req.query).tolist()
    results = hybrid_search(
        collection=memory_client.collection,
        query=req.query,
        query_vector=query_vec,
        top_k=req.top_k,
        filters=req.filters
    )
    return {
        "query": req.query,
        "results": results,
        "total_memories": memory_client.count(),
        "query_time_ms": int((time.time() - start) * 1000)
    }

# ── Fix-It ────────────────────────────────────────────────────────────
@app.post("/fixit")
async def fixit(req: FixItRequest):
    # Get past successful commands (exit_code=0) similar to this error
    query_vec = embedder.encode(f"{req.command} {req.error_output}").tolist()
    past_successes = memory_client.query_successful(query_vec, top_k=3)
    prompt = build_fixit_prompt(req, past_successes)
    response = await query_ollama("deepseek-coder-v2", prompt)
    return response

# ── Stats ─────────────────────────────────────────────────────────────
@app.get("/stats")
async def stats():
    return {
        "total_memories": memory_client.count(),
        "chroma_path": str(CHROMA_PATH),
        "modalities": memory_client.count_by_modality(),
    }

# ── Delete ────────────────────────────────────────────────────────────
@app.delete("/memories")
async def purge_all():
    memory_client.purge()
    return {"status": "purged"}

# ── Background Tasks ──────────────────────────────────────────────────
async def _embed_and_store_log(entry: LogEntry):
    text = f"Command: {entry.command}\nDirectory: {entry.cwd}\nOutput: {entry.output_preview or ''}"
    vector = embedder.encode(text).tolist()
    memory_client.add(
        doc_id=str(uuid.uuid4()),
        document=text,
        embedding=vector,
        metadata={
            "timestamp": entry.timestamp,
            "command": entry.command,
            "exit_code": entry.exit_code,
            "cwd": entry.cwd,
            "modality": "text",
            "session_id": entry.session_id,
        }
    )

async def _process_error_with_screenshot(trigger: ErrorTrigger, screenshot_path: Path):
    img_desc = await describe_image(str(screenshot_path))
    text = f"Command: {trigger.command}\nDirectory: {trigger.cwd}\nError: exit {trigger.exit_code}\nScreen: {img_desc}"
    vector = embedder.encode(text).tolist()
    memory_client.add(
        doc_id=str(uuid.uuid4()),
        document=text,
        embedding=vector,
        metadata={
            "command": trigger.command,
            "exit_code": trigger.exit_code,
            "cwd": trigger.cwd,
            "modality": "hybrid",
            "screenshot_path": str(screenshot_path),
            "image_description": img_desc,
        }
    )

async def _transcribe_and_store(audio_path: Path):
    transcript = transcribe_audio(str(audio_path))
    vector = embedder.encode(transcript).tolist()
    memory_client.add(
        doc_id=str(uuid.uuid4()),
        document=transcript,
        embedding=vector,
        metadata={
            "modality": "audio",
            "audio_path": str(audio_path),
            "audio_transcript": transcript,
        }
    )
```

### 13.2 Next.js Page Structure (`app/page.tsx`)

```tsx
// app/page.tsx — Main Dashboard (Timeline View)
"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import SearchBar from "@/components/SearchBar";
import TimelineView from "@/components/TimelineView";
import { searchMemories } from "@/lib/api";
import type { MemoryFragment, SearchResponse } from "@/lib/types";

export default function Dashboard() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<MemoryFragment[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [stats, setStats] = useState({ total: 0, queryTime: 0 });

  const handleSearch = async (q: string) => {
    if (!q.trim()) return;
    setIsSearching(true);
    try {
      const res: SearchResponse = await searchMemories(q);
      setResults(res.results);
      setStats({ total: res.total_memories, queryTime: res.query_time_ms });
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <main className="min-h-screen bg-[#0a0a0a] text-white font-mono">
      <div className="max-w-4xl mx-auto px-6 py-12">
        <motion.h1
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-3xl font-bold mb-2 text-emerald-400"
        >
          ghost-coder
        </motion.h1>
        <p className="text-zinc-500 mb-8 text-sm">
          {stats.total} memories indexed · all local · zero cloud
        </p>

        <SearchBar
          value={query}
          onChange={setQuery}
          onSearch={handleSearch}
          isLoading={isSearching}
          placeholder="that docker error from last tuesday..."
        />

        {results.length > 0 && (
          <TimelineView results={results} queryTime={stats.queryTime} />
        )}
      </div>
    </main>
  );
}
```

---

*End of TRD — Ghost-Coder v1.0*