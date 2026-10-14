"""
Local dense embedding generation using SentenceTransformers.
Outputs L2-normalized float32 vectors (Cosine Similarity = Dot Product).
"""
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    def __init__(
        self, 
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: str = None
    ):
        self.model_name = model_name
        print(f"[*] Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name, device=device)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"[+] Model loaded. Embedding Dimension: {self.dimension}")

    def embed_texts(self, texts: List[str], batch_size: int = 32, show_progress: bool = True) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            normalize_embeddings=True,
            convert_to_numpy=True
        )
        return embeddings.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        embedding = self.model.encode(
            query,
            normalize_embeddings=True,
            convert_to_numpy=True
        )
        return embedding.astype(np.float32)