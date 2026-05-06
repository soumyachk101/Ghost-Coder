from sentence_transformers import SentenceTransformer
from typing import List
import torch
import logging

logger = logging.getLogger("ghost-coder.pipeline")

class TextEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        logger.info(f"Initializing TextEmbedder on {self.device}...")
        self.model = SentenceTransformer(model_name, device=self.device)
        logger.info(f"✅ TextEmbedder loaded: {model_name}")

    def embed(self, text: str) -> List[float]:
        """Generates a 384-dimensional embedding for the given text."""
        return self.model.encode(text).tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generates embeddings for a list of strings."""
        return self.model.encode(texts).tolist()
