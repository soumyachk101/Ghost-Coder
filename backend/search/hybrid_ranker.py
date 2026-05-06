from typing import List, Dict, Any, Tuple
import logging

logger = logging.getLogger("ghost-coder.search")

def reciprocal_rank_fusion(
    vector_results: List[Tuple[str, float]], 
    keyword_results: List[Tuple[str, float]], 
    k: int = 60
) -> List[Tuple[str, float]]:
    """
    Combines two ranked lists using Reciprocal Rank Fusion.
    Score = sum(1 / (k + rank))
    """
    scores: Dict[str, float] = {}

    # Process vector results
    for rank, (doc_id, _) in enumerate(vector_results, start=1):
        if doc_id not in scores:
            scores[doc_id] = 0
        scores[doc_id] += 1 / (k + rank)

    # Process keyword results
    for rank, (doc_id, _) in enumerate(keyword_results, start=1):
        if doc_id not in scores:
            scores[doc_id] = 0
        scores[doc_id] += 1 / (k + rank)

    # Sort results by the new combined score
    fused_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return fused_results
