"""Audio recording utility — sounddevice + soundfile."""
import logging
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger("ghost-coder.ingestor")

SAMPLE_RATE = 16000
CHANNELS = 1


class AudioRecorder:
    def __init__(self, audio_dir: Optional[Path] = None):
        self.audio_dir = audio_dir or (Path.home() / ".ghost_logs" / "audio")
        self.audio_dir.mkdir(parents=True, exist_ok=True)
        self._frames = []
        self._stream = None
        self._lock = threading.Lock()
        self._current_path: Optional[Path] = None

    def _callback(self, indata, frames, time_info, status):
        if status:
            logger.warning(f"Audio status: {status}")
        with self._lock:
            self._frames.append(indata.copy())

    def start(self) -> Path:
        import sounddevice as sd

        if self._stream is not None:
            logger.warning("Recording already in progress")
            return self._current_path

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._current_path = self.audio_dir / f"{timestamp}_note.wav"
        self._frames = []

        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            callback=self._callback,
        )
        self._stream.start()
        logger.info(f"🎙 Started recording: {self._current_path}")
        return self._current_path

    def stop(self) -> Optional[Path]:
        import numpy as np
        import soundfile as sf

        if self._stream is None:
            logger.warning("No active recording")
            return None

        self._stream.stop()
        self._stream.close()
        self._stream = None

        with self._lock:
            if not self._frames:
                logger.warning("No audio frames captured")
                return None
            audio = np.concatenate(self._frames, axis=0)

        sf.write(str(self._current_path), audio, SAMPLE_RATE, subtype="PCM_16")
        logger.info(f"💾 Saved recording: {self._current_path}")
        path = self._current_path
        self._current_path = None
        self._frames = []
        return path

    @property
    def is_recording(self) -> bool:
        return self._stream is not None
