"""Whisper transcription wrapper (faster-whisper). Lazy-loads model on first call."""
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger("ghost-coder.pipeline")

_model = None
_model_name = "tiny.en"


def _get_model():
    global _model
    if _model is None:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            logger.error("faster-whisper not installed. pip install faster-whisper")
            return None
        logger.info(f"Loading Whisper model: {_model_name}")
        _model = WhisperModel(_model_name, device="cpu", compute_type="int8")
        logger.info("Whisper model loaded")
    return _model


def transcribe_audio(audio_path: str) -> Optional[str]:
    """Transcribe a WAV file to text. Returns None on failure."""
    p = Path(audio_path)
    if not p.exists():
        logger.error(f"Audio file not found: {audio_path}")
        return None

    model = _get_model()
    if model is None:
        return None

    try:
        segments, _ = model.transcribe(str(p), language="en")
        text = " ".join(seg.text for seg in segments).strip()
        logger.info(f"Transcribed {p.name}: {len(text)} chars")
        return text
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        return None
