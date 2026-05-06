"""Builds few-shot prompt for the Fix-It engine."""
from typing import List, Dict, Any


SYSTEM_PROMPT = """You are Ghost-Coder's Fix-It engine. You help developers solve terminal errors by analyzing the error and referencing their past successful commands.
Rules:
- Suggest only commands that will work on macOS (zsh)
- Reference past successful commands when relevant
- Be concise; developers are experienced
- If uncertain, say so explicitly
- Never suggest cloud services or external dependencies"""


def build_fixit_prompt(
    command: str,
    exit_code: int,
    error_output: str,
    cwd: str = "",
    past_successes: List[Dict[str, Any]] = None,
) -> str:
    past_successes = past_successes or []

    context_block = ""
    if past_successes:
        lines = ["[CONTEXT — Past Successful Commands (semantically similar)]"]
        for i, p in enumerate(past_successes, 1):
            ts = p.get("timestamp", "")
            cmd = p.get("command", "")
            lines.append(f"{i}. [{ts}] {cmd} → exit 0")
        context_block = "\n".join(lines) + "\n\n"

    return f"""[SYSTEM]
{SYSTEM_PROMPT}

{context_block}[CURRENT ERROR]
Command: {command}
Exit Code: {exit_code}
Directory: {cwd}
Error Output:
{error_output}

[TASK]
Provide:
1. Root cause (1 sentence)
2. Fix command(s) (runnable)
3. Prevention tip (optional)
"""
