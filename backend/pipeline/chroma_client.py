import chromadb
from pathlib import Path
from typing import Optional, List, Dict, Any
import logging

from config import CONFIG

logger = logging.getLogger("ghost-coder.pipeline")

class ChromaMemoryClient:
    def __init__(self, path: Optional[Path] = None):
        if path is None:
            path = Path(CONFIG["chroma_path"])
        
        self.path = path
        self.client = chromadb.PersistentClient(
            path=str(self.path),
            settings=chromadb.Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        self.collection = self.client.get_or_create_collection(
            name="ghost_memories",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"💾 ChromaDB initialized at {self.path}")

    def add_memory(
        self, 
        doc_id: str, 
        text: str, 
        embedding: List[float], 
        metadata: Dict[str, Any]
    ):
        """Adds a memory fragment to ChromaDB."""
        try:
            self.collection.add(
                ids=[doc_id],
                documents=[text],
                embeddings=[embedding],
                metadatas=[metadata]
            )
            logger.info(f"✅ Memory added: {doc_id}")
        except Exception as e:
            logger.error(f"❌ Failed to add memory: {e}")

    def query_memories(
        self, 
        query_embeddings: List[List[float]], 
        n_results: int = 3,
        where: Optional[Dict[str, Any]] = None
    ):
        """Queries memories from ChromaDB."""
        try:
            return self.collection.query(
                query_embeddings=query_embeddings,
                n_results=n_results,
                where=where
            )
        except Exception as e:
            logger.error(f"❌ Query failed: {e}")
            return None

    def delete_memory(self, doc_id: str):
        """Deletes a specific memory."""
        self.collection.delete(ids=[doc_id])

    def purge_all(self):
        """Wipes all data from the collection."""
        self.client.reset()
        self.collection = self.client.get_or_create_collection(
            name="ghost_memories",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("🗑️ All memories purged.")
