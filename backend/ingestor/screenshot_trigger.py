import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger("ghost-coder.ingestor")

def capture_screenshot(label: str = "error") -> Optional[Path]:
    """
    Captures a screenshot using the macOS 'screencapture' utility.
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_dir = Path.home() / ".ghost_logs" / "screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = screenshot_dir / f"{timestamp}_{label}.png"
        
        # -x: No sound
        # -t png: PNG format
        subprocess.run([
            "screencapture",
            "-x",
            "-t", "png",
            str(output_path)
        ], check=True)
        
        logger.info(f"📸 Screenshot captured: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"❌ Failed to capture screenshot: {e}")
        return None
