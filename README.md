# 👻 Ghost-Coder

**Your Terminal's Memory Layer** — A fully local, AI-powered assistant that watches your terminal, remembers every command, and helps you fix errors using on-device LLMs.

> No cloud. No telemetry. Everything runs on your machine.

---

## ✨ Features

- **🧠 Semantic Memory** — Every terminal command is embedded and stored in ChromaDB for instant recall.
- **🔍 Hybrid Search** — Combines vector similarity (MiniLM) + keyword ranking (BM25) via Reciprocal Rank Fusion.
- **⚡ Fix-It Engine** — Failed commands are automatically analyzed by Deepseek-Coder-V2 with streaming responses.
- **👁️ Vision Agent** — Terminal errors trigger a screenshot, analyzed by Moondream for visual context.
- **🎯 Zero Latency Shell** — Zsh hooks capture commands atomically without slowing your terminal.
- **🖥️ Dashboard** — A glassmorphic dark-mode UI served directly from the backend.

---

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Zsh Hook  │───▶│  FastAPI API  │───▶│  ChromaDB   │
│ (preexec/   │    │  (Port 8000)  │    │  (Vectors)  │
│  precmd)    │    │               │    └─────────────┘
└─────────────┘    │  + BM25 Index │
                   │  + Log Watcher│    ┌─────────────┐
                   │  + Vision     │───▶│   Ollama     │
                   │  + Fix-It     │    │ deepseek-v2  │
                   └──────┬────────┘    │ moondream    │
                          │             └─────────────┘
                   ┌──────▼────────┐
                   │   Dashboard   │
                   │  (Vanilla JS) │
                   └───────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.12+**
- **Ollama** (`brew install ollama`)
- **macOS** (for screenshot capture)

### Setup
```bash
git clone https://github.com/soumyachk101/Ghost-Coder.git
cd Ghost-Coder
python3.12 -m venv venv
source venv/bin/activate
chmod +x SETUP.sh
./SETUP.sh
```

### Run
```bash
# Start the backend (serves API + Dashboard)
cd backend && python3 main.py
```

Then open a **new terminal tab** (to activate the Zsh hooks) and start using your terminal normally.

### Access
- **Dashboard**: [http://localhost:8000](http://localhost:8000)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 🐚 Shell Commands

After setup, these commands are available in any terminal:

| Command | Description |
|---------|-------------|
| `ghost search` | Open the dashboard in your browser |
| `ghost status` | Check backend health |
| `ghost record` | Start an audio note (requires Whisper) |
| `ghost stop` | Stop recording |
| `ghost purge` | Wipe all stored memories |

---

## 📁 Project Structure

```
Ghost-Coder/
├── SETUP.sh                    # One-command setup
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── pipeline/
│   │   ├── chroma_client.py    # ChromaDB wrapper
│   │   └── text_embedder.py    # MiniLM embedding
│   ├── ingestor/
│   │   ├── log_watcher.py      # File watcher (watchdog)
│   │   ├── screenshot_trigger.py # macOS screencapture
│   │   └── vision_agent.py     # Moondream analysis
│   ├── search/
│   │   ├── keyword_search.py   # BM25 index
│   │   └── hybrid_ranker.py    # RRF fusion
│   └── fixit/
│       └── ollama_client.py    # Streaming LLM client
├── frontend/
│   ├── index.html              # Dashboard layout
│   ├── style.css               # Glassmorphic dark theme
│   └── app.js                  # Client-side logic
├── zsh/
│   └── ghost_logger.zsh        # Shell hooks
├── scripts/
│   ├── setup_dirs.sh           # Directory initialization
│   └── install_models.sh       # Ollama model puller
└── Docs/
    ├── system-design.md
    ├── trd.md
    ├── ai-instruction.md
    └── uiux.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | System status |
| `GET` | `/memories` | List all stored memories |
| `POST` | `/ingest/log` | Ingest a command entry |
| `POST` | `/ingest/error` | Trigger error capture + vision |
| `POST` | `/search` | Hybrid semantic + keyword search |
| `POST` | `/fixit/stream` | Streaming fix-it reasoning (SSE) |
| `DELETE` | `/settings/purge` | Wipe all memories |

---

## 🛡️ Privacy

- **100% Local** — No data leaves your machine
- **Sensitive Command Filtering** — Commands matching patterns like `password`, `secret`, `token`, `api_key` are never logged
- **Restrictive Permissions** — Data directories use `chmod 700`

---

## 📄 License

MIT
