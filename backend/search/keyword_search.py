from rank_bm25 import BM25Okapi
import pickle
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
import logging

from config import CONFIG

logger = logging.getLogger("ghost-coder.search")

class BM25Index:
    def __init__(self, index_path: Optional[Path] = None):
        if index_path is None:
            index_path = Path(CONFIG["bm25_path"])
        
        self.index_path = index_path
        self.doc_ids: List[str] = []
        self.corpus: List[str] = []
        self.bm25: Optional[BM25Okapi] = None
        self.load()

    def build(self, documents: List[Dict[str, Any]]):
        """Builds the index from a list of document dicts containing 'id' and 'text'."""
        self.doc_ids = [d["id"] for d in documents]
        self.corpus = [d["text"] for d in documents]
        tokenized_corpus = [d["text"].lower().split() for d in documents]
        self.bm25 = BM25Okapi(tokenized_corpus)
        logger.info(f"📚 BM25 index built with {len(self.doc_ids)} documents.")
        self.save()

    def add(self, doc_id: str, text: str):
        """Adds a single document and rebuilds the index (efficient for small datasets)."""
        self.doc_ids.append(doc_id)
        self.corpus.append(text)
        tokenized_corpus = [c.lower().split() for c in self.corpus]
        self.bm25 = BM25Okapi(tokenized_corpus)
        self.save()

    def search(self, query: str, top_k: int = 20) -> List[Tuple[str, float]]:
        """Returns a list of (doc_id, score) tuples."""
        if not self.bm25:
            return []
        
        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        
        # Rank doc_ids by score
        results = sorted(zip(self.doc_ids, scores), key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def clear(self):
        """Wipes all documents from the index and removes the persisted file."""
        self.doc_ids = []
        self.corpus = []
        self.bm25 = None
        try:
            if self.index_path.exists():
                self.index_path.unlink()
        except Exception as e:
            logger.error(f"Failed to remove BM25 index file: {e}")
        logger.info("🗑️ BM25 index cleared.")

    def save(self):
        try:
            self.index_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.index_path, "wb") as f:
                pickle.dump({
                    "doc_ids": self.doc_ids,
                    "corpus": self.corpus
                }, f)
        except Exception as e:
            logger.error(f"Failed to save BM25 index: {e}")

    def load(self):
        try:
            if self.index_path.exists():
                with open(self.index_path, "rb") as f:
                    data = pickle.load(f)
                    self.doc_ids = data["doc_ids"]
                    self.corpus = data["corpus"]
                    tokenized_corpus = [c.lower().split() for c in self.corpus]
                    self.bm25 = BM25Okapi(tokenized_corpus)
                logger.info(f"✅ BM25 index loaded from {self.index_path}")
        except Exception as e:
            logger.error(f"Failed to load BM25 index: {e}")
