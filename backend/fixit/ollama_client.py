import httpx
import json
import logging
from typing import AsyncGenerator, Optional

from config import CONFIG

logger = logging.getLogger("ghost-coder.fixit")

OLLAMA_URL = CONFIG["ollama_base_url"] + "/api/generate"
DEFAULT_MODEL = CONFIG["fixit_model"]


async def stream_ollama(prompt: str, model: str = DEFAULT_MODEL) -> AsyncGenerator[str, None]:
    """Stream raw token chunks from Ollama."""
    payload = {"model": model, "prompt": prompt, "stream": True}
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", OLLAMA_URL, json=payload) as response:
                if response.status_code != 200:
                    yield f"Error: Ollama returned {response.status_code}"
                    return
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if "response" in chunk:
                        yield chunk["response"]
                    if chunk.get("done"):
                        break
    except Exception as e:
        logger.error(f"Ollama streaming failed: {e}")
        yield f"\n\n[error] Could not reach Ollama at {OLLAMA_URL}: {e}"


async def stream_fixit_reasoning(
    prompt: str,
    model: str = DEFAULT_MODEL,
) -> AsyncGenerator[str, None]:
    """SSE-formatted stream of fix-it reasoning."""
    async for chunk in stream_ollama(prompt, model=model):
        # SSE: each event is `data: <json>\n\n`
        yield f"data: {json.dumps({'token': chunk})}\n\n"
    yield f"data: {json.dumps({'done': True})}\n\n"
