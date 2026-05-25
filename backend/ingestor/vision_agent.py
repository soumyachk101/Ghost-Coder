import httpx
import json
import base64
import logging
from pathlib import Path

from config import CONFIG

logger = logging.getLogger("ghost-coder")

OLLAMA_URL = CONFIG["ollama_base_url"] + "/api/generate"
VISION_MODEL = CONFIG["vision_model"]

async def describe_error_screenshot(image_path: Path) -> str:
    """Uses Moondream via Ollama to describe the terminal error in a screenshot."""
    if not image_path.exists():
        return "Screenshot not found."

    try:
        with open(image_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode('utf-8')

        payload = {
            "model": VISION_MODEL,
            "prompt": "What terminal error or message is shown in this image? Summarize it concisely.",
            "images": [img_base64],
            "stream": False
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "Could not analyze image.")
            else:
                return f"Vision error: {response.status_code}"
                
    except Exception as e:
        logger.error(f"Vision analysis failed: {e}")
        return f"Vision analysis failed: {str(e)}"
