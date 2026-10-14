"""
Qdrant Vector Store wrapper with embedded local/in-memory or server execution.
Supports cosine similarity search and payload metadata filtering.
"""
from typing import List, Tuple, Dict, Any, Optional
from pathlib import Path
import numpy as np

from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct

from ingestion.schema import Chunk


class QdrantVectorStore:
    def __init__(
        self,
        collection_name: str = "system_design_chunks",
        dimension: int = 384,
        storage_path: Optional[str] = None,
        url: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        self.collection_name = collection_name
        self.dimension = dimension

        if url:
            print(f"[*] Connecting to Qdrant server at: {url}")
            self.client = QdrantClient(url=url, api_key=api_key)
        elif storage_path:
            path = Path(storage_path)
            path.mkdir(parents=True, exist_ok=True)
            print(f"[*] Initializing local disk-backed Qdrant at: {path.resolve()}")
            self.client = QdrantClient(path=str(path))
        else:
            print("[*] Initializing in-memory Qdrant instance...")
            self.client = QdrantClient(location=":memory:")

        self._ensure_collection()

    def _ensure_collection(self) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.dimension,
                    distance=Distance.COSINE
                )
            )
            print(f"[+] Created collection '{self.collection_name}' with Cosine distance.")
        else:
            print(f"[i] Collection '{self.collection_name}' already exists.")

    def add_chunks(
        self, 
        chunks: List[Chunk], 
        embeddings: np.ndarray, 
        batch_size: int = 128
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError(f"Mismatch: {len(chunks)} chunks vs {len(embeddings)} embeddings")

        total = len(chunks)
        print(f"[*] Uploading {total} records to Qdrant collection '{self.collection_name}'...")

        for i in range(0, total, batch_size):
            batch_chunks = chunks[i : i + batch_size]
            batch_vectors = embeddings[i : i + batch_size]

            points = []
            for idx, (chunk, vector) in enumerate(zip(batch_chunks, batch_vectors)):
                point_id = i + idx
                payload = dict(chunk.metadata)
                payload["text"] = chunk.text
                payload["chunk_id"] = chunk.chunk_id

                points.append(PointStruct(
                    id=point_id,
                    vector=vector.tolist(),
                    payload=payload
                ))

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

        count = self.client.count(collection_name=self.collection_name).count
        print(f"[+] Upload complete. Total points in collection: {count}")

    def search(
        self, 
        query_vector: np.ndarray, 
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[Chunk, float]]:
        query_list = query_vector.tolist() if isinstance(query_vector, np.ndarray) else query_vector

        query_filter = None
        if filter_dict:
            must_conditions = []
            for k, v in filter_dict.items():
                must_conditions.append(
                    models.FieldCondition(key=k, match=models.MatchValue(value=v))
                )
            query_filter = models.Filter(must=must_conditions)

        if hasattr(self.client, "query_points"):
            response = self.client.query_points(
                collection_name=self.collection_name,
                query=query_list,
                limit=top_k,
                query_filter=query_filter
            )
            hits = response.points
        else:
            hits = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_list,
                limit=top_k,
                query_filter=query_filter
            )

        results: List[Tuple[Chunk, float]] = []
        for hit in hits:
            payload = dict(hit.payload)
            text = payload.pop("text", "")
            chunk_id = payload.pop("chunk_id", str(hit.id))
            
            chunk = Chunk(
                chunk_id=chunk_id,
                text=text,
                metadata=payload
            )
            results.append((chunk, float(hit.score)))

        return results