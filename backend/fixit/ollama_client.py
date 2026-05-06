import httpx
import json
import logging
from typing import AsyncGenerator

logger = logging.getLogger("ghost-coder")

OLLAMA_URL = "http://localhost:11434/api/generate"

FIXIT_PROMPT_TEMPLATE = """
You are Ghost-Coder, a terminal intelligence expert. 
The user ran a command that failed. Analyze the context and provide a concise fix.

CONTEXT:
Command: {command}
Exit Code: {exit_code}
Error Output: {error_output}

INSTRUCTION:
1. Explain why it failed in one sentence.
2. Provide the exact command to fix it.
3. Suggest a preventative measure if applicable.

RESPONSE:
"""

async def stream_fixit_reasoning(command: str, exit_code: int, error_output: str) -> AsyncGenerator[str, None]:
    prompt = FIXIT_PROMPT_TEMPLATE.format(
        command=command,
        exit_code=exit_code,
        error_output=error_output
    )
    
    payload = {
        "model": "deepseek-coder-v2",
        "prompt": prompt,
        "stream": True
    }
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", OLLAMA_URL, json=payload) as response:
                if response.status_code != 200:
                    yield f"Error: Ollama returned {response.status_code}"
                    return
                
                async for line in response.aiter_lines():
                    if line:
                        chunk = json.loads(line)
                        if "response" in chunk:
                            yield chunk["response"]
                        if chunk.get("done"):
                            break
    except Exception as e:
        logger.error(f"Ollama streaming failed: {e}")
        yield f"Error: Could not connect to Ollama. Ensure it is running at {OLLAMA_URL}"
