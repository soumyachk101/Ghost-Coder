"""Centralized configuration for Ghost-Coder."""
from pathlib import Path
import json
import os

HOME = Path.home()

DEFAULTS = {
    "log_file": str(HOME / ".ghost_logs" / "session.log"),
    "chroma_path": str(HOME / ".ghost_coder" / "chroma"),
    "screenshot_dir": str(HOME / ".ghost_logs" / "screenshots"),
    "audio_dir": str(HOME / ".ghost_logs" / "audio"),
    "bm25_path": str(HOME / ".ghost_coder" / "bm25_index.pkl"),
    "embedding_model": "all-MiniLM-L6-v2",
    "whisper_model": "tiny.en",
    "ollama_base_url": "http://localhost:11434",
    "fixit_model": "deepseek-coder-v2",
    "vision_model": "moondream",
    "search_top_k": 3,
    "rrf_k": 60,
    "auto_screenshot_on_error": True,
    "delete_audio_after_transcription": True,
    "max_output_preview_chars": 500,
    "fastapi_host": "127.0.0.1",
    "fastapi_port": 8000,
}

CONFIG_PATH = HOME / ".ghost_coder" / "config.json"


def load_config() -> dict:
    cfg = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH) as f:
                user = json.load(f)
                cfg.update(user)
        except Exception:
            pass
    return cfg


CONFIG = load_config()
