"""Retrieves past successful commands semantically related to a failure."""
import logging
from typing import List, Dict, Any

logger = logging.getLogger("ghost-coder.fixit")


def fetch_past_successes(memory_client, query_vector: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
    """Query Chroma for prior commands with exit_code=0 similar to query."""
    try:
        results = memory_client.query_memories(
            query_embeddings=[query_vector],
            n_results=top_k * 5,
            where={"exit_code": 0},
        )
        if not results or not results.get("ids") or not results["ids"][0]:
            return []
        out = []
        for i, mem_id in enumerate(results["ids"][0]):
            md = results["metadatas"][0][i] or {}
            out.append({
                "id": mem_id,
                "command": md.get("command", results["documents"][0][i]),
                "timestamp": md.get("timestamp", ""),
                "cwd": md.get("cwd", ""),
            })
            if len(out) >= top_k:
                break
        return out
    except Exception as e:
        logger.error(f"Past success retrieval failed: {e}")
        return []
