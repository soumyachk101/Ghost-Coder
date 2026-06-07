<div align="center">

# 👻 Ghost-Coder

### *Your terminal remembers. Ghost-Coder understands.*

**A fully-local, multimodal memory layer for your terminal — built for engineers who can't ship their code to the cloud.**

[![Status](https://img.shields.io/badge/status-v1.0--alpha-emerald?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](#-license)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5-FF6B35?style=for-the-badge)](#)
[![Ollama](https://img.shields.io/badge/Ollama-local-000?style=for-the-badge&logo=ollama&logoColor=white)](#)
[![Privacy](https://img.shields.io/badge/data%20egress-zero-success?style=for-the-badge)](#-privacy-guarantees)
[![Platform](https://img.shields.io/badge/macOS-Apple%20Silicon-lightgrey?style=for-the-badge&logo=apple)](#)

<sub>Hybrid retrieval (vector + BM25 + RRF) · Streaming on-device LLM Fix-It · Vision agent on errors · Whisper voice notes · 100% offline</sub>

</div>

---

## 📚 Table of Contents

1. [Why Ghost-Coder](#-why-ghost-coder)
2. [Feature Matrix](#-feature-matrix)
3. [Architecture](#-architecture)
4. [Quick Start](#-quick-start)
5. [Shell Commands](#-shell-commands)
6. [API Reference](#-api-reference)
7. [Project Structure](#-project-structure)
8. [Configuration](#-configuration)
9. [Performance Targets](#-performance-targets)
10. [Privacy Guarantees](#-privacy-guarantees)
11. [Troubleshooting](#-troubleshooting)
12. [Roadmap](#-roadmap)
13. [Contributing](#-contributing)
14. [License](#-license)

---

## 🎯 Why Ghost-Coder

> **The Developer Memory Problem**
>
> *"I fixed that Docker networking bug last Tuesday — what was the command?"*
> *"There was a screenshot of that config that worked — where did I save it?"*
> *"I recorded a voice note explaining this workaround. I can't find it."*

Your terminal forgets. `~/.zsh_history` is a flat text file with no semantic understanding. Screenshots vanish into Downloads. Voice notes go untranscribed. Cloud assistants like Copilot or Cursor solve some of this — but they ship every keystroke to a remote inference endpoint, which is unacceptable for proprietary, security-sensitive, or NDA-bound work.

**Ghost-Coder is the offline alternative.** It silently observes your shell, captures error screenshots and voice memos, embeds everything with on-device models, and serves a sub-500ms semantic search across your entire developer history — without a single packet leaving your machine.

---

## ⚡ Feature Matrix

| Capability | Powered by | Status |
|---|---|:---:|
| 🧠 **Semantic memory** of every shell command | `sentence-transformers` (MiniLM-L6-v2, 384-dim) on MPS | ✅ |
| 🔀 **Hybrid search** — vector + BM25 fused via Reciprocal Rank Fusion | ChromaDB + `rank-bm25` | ✅ |
| ⚡ **Fix-It engine** with few-shot context from past successes | `deepseek-coder-v2` via Ollama (SSE stream) | ✅ |
| 👁 **Vision agent** auto-captures screen on non-zero exit | macOS `screencapture` + `moondream` | ✅ |
| 🎙 **Voice notes** with offline transcription | `sounddevice` + `openai-whisper` (`tiny.en`) | ✅ |
| 🐚 **Zero-overhead Zsh hooks** (preexec / precmd) | Native zsh, no daemon overhead | ✅ |
| 🖥 **Dark dashboard** — live timeline, ⌘K search, streaming Fix-It modal | Next.js 14 · App Router · Tailwind CSS (port 3000) | ✅ |
| 🔒 **Sensitive command filtering** (regex deny-list) | Configurable in `ghost_logger.zsh` | ✅ |
| 💾 **Persistent vector store** survives restarts | ChromaDB HNSW (cosine) | ✅ |
| 🚫 **Zero network egress** — verifiable | All inference + storage local | ✅ |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        GHOST-CODER SYSTEM                               │
│                                                                         │
│   ┌──────────────┐      ┌──────────────────┐      ┌────────────────┐    │
│   │  ZSH HOOKS   │ ───▶ │  FASTAPI BACKEND │ ───▶ │   CHROMADB     │    │
│   │  preexec /   │ JSON │  :8000           │      │  HNSW · cosine │    │
│   │  precmd      │      │                  │      │  384-dim       │    │
│   └──────────────┘      │  • Log Watcher   │      └────────────────┘    │
│         │               │  • BM25 Index    │                            │
│   session.log           │  • Hybrid Ranker │      ┌────────────────┐    │
│   (JSONL)               │  • Vision Agent  │ ───▶ │  OLLAMA        │    │
│                         │  • Fix-It (SSE)  │      │  :11434        │    │
│   ┌──────────────┐      │  • Audio Pipe    │      │                │    │
│   │  SCREENCAP   │ ───▶ │                  │      │ deepseek-v2    │    │
│   │  (on error)  │      └────────┬─────────┘      │ moondream      │    │
│   └──────────────┘               │                └────────────────┘    │
│                                  │                                      │
│   ┌──────────────┐               │                ┌────────────────┐    │
│   │ MIC capture  │ ──── WAV ─────┘            ───▶│  WHISPER       │    │
│   │ ghost record │                                │  tiny.en       │    │
│   └──────────────┘                                └────────────────┘    │
│                                                                         │
│                         ┌──────────────────┐                            │
│                         │  NEXT.JS 14 UI   │ ◀── :3000                  │
│                         │  App Router ·    │                            │
│                         │  ⌘K · timeline   │                            │
│                         │  · Fix-It modal  │                            │
│                         └──────────────────┘                            │
└─────────────────────────────────────────────────────────────────────────┘
```

### Retrieval Pipeline

```
                  ┌────────────────┐
   user query ───▶│  MiniLM-L6-v2  │──▶ 384-dim vector ──┐
                  └────────────────┘                     │
                  ┌────────────────┐                     ├──▶ Reciprocal Rank Fusion
                  │  BM25 tokens   │──▶ keyword ranks ───┘    score = Σ 1/(k+rank)
                  └────────────────┘                          k = 60
                                                              │
                                                              ▼
                                                       Top-K results
                                                       + metadata
                                                       + scores
```

### Fix-It Prompt Assembly

The Fix-It engine retrieves the **top-3 semantically similar past commands with `exit_code = 0`** from ChromaDB, injects them as few-shot examples into a structured prompt, and streams `deepseek-coder-v2` reasoning back to the dashboard via Server-Sent Events.

---

## 🚀 Quick Start

### Prerequisites

| Tool | Version | Install |
|---|---|---|
| macOS | Ventura 13.0+ | — |
| Python | 3.11+ | `brew install python@3.11` |
| Ollama | 0.3.0+ | `brew install ollama` |
| ffmpeg | 6.0+ | `brew install ffmpeg` *(for Whisper)* |
| Zsh | 5.9+ (default) | preinstalled |

### Install

```bash
git clone https://github.com/soumyachk101/Ghost-Coder.git
cd Ghost-Coder

python3.12 -m venv venv
source venv/bin/activate

chmod +x SETUP.sh
./SETUP.sh
```

The setup script will:
1. Create `.ghost_data/` inside the project root (logs, queue, screenshots, audio)
2. Install Python dependencies into the active venv
3. Install Node.js dependencies for the Next.js frontend
4. Pull `deepseek-coder-v2` (8.9 GB) and `moondream` (1.7 GB) via Ollama
5. Append the Zsh hook to `~/.zshrc`

### Run

```bash
# Terminal 1 — FastAPI backend (API on :8000)
cd backend && python3 main.py

# Terminal 2 — Next.js dashboard (UI on :3000)
cd frontend && npm run dev
```

Open a **new terminal tab** (to load the Zsh hooks) and start working normally. Every command is captured, embedded, and queryable in seconds.

### Access

- **Dashboard:** http://localhost:3000
- **Health:** http://localhost:8000/health
- **API:** http://localhost:8000

---

## 🐚 Shell Commands

| Command | Description |
|---|---|
| `ghost search` | Open Next.js dashboard (localhost:3000) in browser |
| `ghost status` | Pretty-print backend health |
| `ghost record` | Begin offline voice note |
| `ghost stop` | End recording → Whisper → embed |
| `ghost purge` | Wipe **all** memories, screenshots, audio |

---

## 🔌 API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Status of embedder, Chroma, BM25, recording |
| `GET` | `/stats` | Memory counts by modality |
| `GET` | `/memories?limit=N` | Recent memories (timeline) |
| `POST` | `/ingest/log` | Async embed + index a log entry |
| `POST` | `/ingest/error` | Capture screenshot + vision-describe + index |
| `POST` | `/audio/start` | Begin mic capture |
| `POST` | `/audio/stop` | Stop, transcribe (Whisper), index |
| `POST` | `/search` | Hybrid vector+BM25+RRF search |
| `POST` | `/fixit/stream` | SSE stream of LLM-generated fix |
| `DELETE` | `/settings/purge` | Wipe ChromaDB + BM25 |

### Example — `/search`

```bash
curl -s -X POST http://localhost:8000/search \
  -H 'Content-Type: application/json' \
  -d '{"query":"docker network error","top_k":3}' | jq
```

```json
{
  "query": "docker network error",
  "results": [
    {
      "id": "1f9d…",
      "command": "docker-compose up --build",
      "metadata": {
        "timestamp": "2026-04-30T09:14:22+05:30",
        "exit_code": 1,
        "cwd": "/Users/arjun/projects/myapp",
        "modality": "hybrid",
        "screenshot_path": "/Users/arjun/Ghost-Coder/.ghost_data/screenshots/20260430_091422_error.png",
        "image_description": "Terminal showing: network ghost_default not found"
      },
      "score": 0.0312
    }
  ],
  "total_memories": 1847,
  "query_time_ms": 187
}
```

### Example — `/fixit/stream` (SSE)

```bash
curl -N -X POST http://localhost:8000/fixit/stream \
  -H 'Content-Type: application/json' \
  -d '{"command":"docker-compose up","exit_code":1,"error_output":"network ghost_default not found","cwd":"/Users/arjun/app"}'
```

```
data: {"token": "Root"}
data: {"token": " cause"}
data: {"token": ":"}
…
data: {"done": true}
```

---

## 📁 Project Structure

```
Ghost-Coder/
├── SETUP.sh                          # One-command bootstrap
├── README.md
├── .ghost_data/                      # Runtime data (gitignored)
│   ├── logs/session.log              # JSONL command log
│   ├── queue/                        # File-based ingest queue
│   ├── screenshots/                  # Error screenshots (PNG)
│   └── audio/                        # Voice note WAVs
│
├── Docs/
│   ├── prd.md                        # Product Requirements
│   ├── trd.md                        # Technical Requirements
│   ├── system-design.md
│   ├── ai-instruction.md
│   └── uiux.md
│
├── backend/
│   ├── main.py                       # FastAPI app + lifespan + all routes
│   ├── config.py                     # Centralized CONFIG dict + data paths
│   ├── requirements.txt
│   │
│   ├── pipeline/
│   │   ├── text_embedder.py          # MiniLM-L6-v2 on MPS / CPU
│   │   ├── chroma_client.py          # Persistent HNSW (cosine, 384-dim)
│   │   ├── image_processor.py        # moondream image description via Ollama
│   │   └── audio_transcriber.py      # Whisper tiny.en (lazy-loaded)
│   │
│   ├── ingestor/
│   │   ├── log_watcher.py            # watchdog → /ingest/log
│   │   ├── queue_processor.py        # File-based queue watchdog (background)
│   │   ├── screenshot_trigger.py     # macOS screencapture on error
│   │   ├── vision_agent.py           # moondream image → text description
│   │   └── audio_recorder.py         # sounddevice → WAV
│   │
│   ├── search/
│   │   ├── keyword_search.py         # BM25Okapi index (pickled)
│   │   ├── vector_search.py          # ChromaDB cosine similarity search
│   │   ├── hybrid_ranker.py          # Reciprocal Rank Fusion (k=60)
│   │   └── explainer.py              # One-line LLM relevance explanation
│   │
│   └── fixit/
│       ├── ollama_client.py          # SSE stream from Ollama
│       ├── context_retriever.py      # Past-success retrieval (exit_code=0)
│       └── prompt_builder.py         # Few-shot prompt assembly
│
├── frontend/                         # Next.js 14 App Router dashboard
│   ├── app/
│   │   ├── layout.tsx                # Root layout + NavSidebar
│   │   ├── globals.css               # Tailwind base + dark theme tokens
│   │   ├── page.tsx                  # Timeline page (/ route)
│   │   ├── search/page.tsx           # Hybrid search page (/search)
│   │   └── settings/page.tsx         # Health, audio controls, danger zone
│   ├── components/
│   │   ├── NavSidebar.tsx            # Sidebar with active-route highlight
│   │   ├── ResultCard.tsx            # Memory card (command, exit code, badges)
│   │   ├── TimelineView.tsx          # Auto-refresh memory timeline
│   │   ├── SearchBar.tsx             # ⌘K focus · Enter to search
│   │   ├── FixItModal.tsx            # SSE streaming Fix-It modal + copy button
│   │   ├── ScreenshotThumb.tsx       # Expandable error screenshot
│   │   └── AudioPlayer.tsx           # Whisper transcript display
│   ├── lib/
│   │   ├── api.ts                    # Typed API client (fetch + SSE)
│   │   └── types.ts                  # Shared TypeScript interfaces
│   ├── next.config.mjs
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── package.json
│
├── zsh/
│   └── ghost_logger.zsh              # preexec / precmd hooks + ghost CLI
│
└── scripts/
    ├── setup_dirs.sh                 # mkdir .ghost_data subdirs
    ├── install_models.sh             # ollama pull
    └── purge.sh                      # API-first full data wipe
```

---

## ⚙️ Configuration

Override defaults at `~/.ghost_coder/config.json` (created on first run if absent):

```json
{
  "embedding_model": "all-MiniLM-L6-v2",
  "whisper_model": "tiny.en",
  "fixit_model": "deepseek-coder-v2",
  "vision_model": "moondream",
  "search_top_k": 3,
  "rrf_k": 60,
  "auto_screenshot_on_error": true,
  "delete_audio_after_transcription": true
}
```

### Excluding sensitive commands

Edit `GHOST_EXCLUDE_PATTERNS` in `zsh/ghost_logger.zsh`. Defaults already strip:
`password`, `passwd`, `secret`, `token`, `api_key`, `export.*KEY`, `export.*SECRET`, `export.*TOKEN`, `ssh-add`, `gpg`, `keychain`.

---

## 📊 Performance Targets

| Metric | Target | Backed by |
|---|:---:|---|
| Search latency (p95) | **< 500 ms** | ChromaDB HNSW + BM25 in-memory |
| Embedding lag after log write | **< 3 s** | watchdog + async background tasks |
| Screenshot trigger after error | **< 2 s** | zsh hook → curl → screencapture |
| Whisper `tiny.en` (30s clip) | **< 10 s** | MPS-friendly model |
| Dashboard initial load | **< 1 s** | Static assets, no SSR |
| ChromaDB query (10k vectors) | **< 200 ms** | HNSW cosine, persistent |
| Vector capacity (single device) | **500k** | Apple Silicon, 16 GB RAM |

---

## 🔒 Privacy Guarantees

- **Zero network egress.** All inference (embeddings, vision, LLM, transcription) runs locally. Verify with `lsof -i -P` while idle.
- **Local data only.** All runtime data lives in `.ghost_data/` inside the project directory, never in a system-wide location.
- **Sensitive command filtering.** Regex deny-list in the Zsh hook prevents secrets from ever hitting disk.
- **Audio auto-purge.** WAVs are deleted after Whisper transcription (configurable).
- **One-command nuke.** `ghost purge` (or the Danger Zone button in Settings) deletes ChromaDB, BM25, screenshots, audio, and the session log.
- **No telemetry.** ChromaDB anonymized telemetry is disabled at client init.

---

## 🛠 Troubleshooting

<details>
<summary><b>Backend exits with <code>OSError: [Errno 48] Address already in use</code></b></summary>

```bash
lsof -ti:8000 | xargs kill -9
```
</details>

<details>
<summary><b>Ollama returns <code>model 'deepseek-coder-v2' not found</code></b></summary>

```bash
ollama serve &              # ensure daemon is running
ollama pull deepseek-coder-v2
ollama pull moondream
```
</details>

<details>
<summary><b>Zsh hook not firing in new tabs</b></summary>

Check that `source ".../zsh/ghost_logger.zsh"` is in `~/.zshrc`, then:

```bash
exec zsh -l
echo $GHOST_LOG_FILE        # should print <project>/.ghost_data/logs/session.log
```
</details>

<details>
<summary><b>Screenshot capture fails silently</b></summary>

macOS requires Screen Recording permission for `screencapture`:
**System Settings → Privacy & Security → Screen Recording → enable Terminal / iTerm**.
</details>

<details>
<summary><b>Whisper import fails</b></summary>

setuptools 82+ breaks the openai-whisper build. Pin it first:

```bash
pip install "setuptools<82"
pip install openai-whisper==20231117
brew install ffmpeg
```
</details>

<details>
<summary><b>MPS warnings on Apple Silicon</b></summary>

`sentence-transformers` will fall back to CPU automatically. To force CPU:

```python
# backend/pipeline/text_embedder.py
self.device = "cpu"
```
</details>

---

## 🗺 Roadmap

- [x] **Phase 1 — Foundation:** Zsh hooks, FastAPI scaffold, MiniLM embeddings, basic search
- [x] **Phase 2 — Multimodal:** Screenshot trigger, moondream vision, Whisper audio
- [x] **Phase 3 — Intelligence:** Hybrid search (vector + BM25 + RRF), Fix-It with few-shot context
- [x] **Phase 4 — Dashboard:** Next.js 14 App Router · Timeline, ⌘K search, SSE Fix-It modal, settings page
- [ ] **Phase 5 — Polish:** Network monitor panel, exclusion-rule UI, `brew install ghost-coder`
- [ ] **Future:** Project-scoped memory, optional Linux support, MCP server bridge

---

## 🤝 Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

We are especially looking for:

- Linux / WSL2 capture path (drop-in for `screencapture`)
- Alternative embedders (BGE-small, GTE-small benchmarks)
- BM25 → SPLADE upgrade
- Native menubar app shell

```bash
git checkout -b feature/your-feature
# ... hack ...
pytest backend/tests
git commit -m "feat: your feature"
```

Please keep the **zero-egress invariant** — any change that touches the network must be opt-in and clearly documented.

---

## 📄 License

MIT © 2026 Ghost-Coder Team

---

<div align="center">

**Built with the conviction that your terminal history shouldn't be someone else's training data.**

<sub>Made on a MacBook · Powered by Apple Silicon · Zero packets harmed</sub>

</div>
