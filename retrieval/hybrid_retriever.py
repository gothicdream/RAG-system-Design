"""
Unified Hybrid Retriever Facade.
Combines Qdrant Dense + BM25 Sparse + RRF.
"""
from typing import List, Tuple, Optional, Dict, Any

from ingestion.schema import Chunk
from retrieval.embeddings import EmbeddingModel
from retrieval.vector_store import QdrantVectorStore
from retrieval.bm25_search import BM25Retriever
from retrieval.fusion import RankFusion


class HybridRetriever:
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: QdrantVectorStore,
        bm25_retriever: BM25Retriever,
        rrf_k: int = 60,
        candidate_multiplier: int = 3
    ):
        self.embedder = embedding_model
        self.vector_store = vector_store
        self.bm25 = bm25_retriever
        self.fusion = RankFusion()
        self.rrf_k = rrf_k
        self.candidate_multiplier = candidate_multiplier

    def retrieve(
        self, 
        query: str, 
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[Chunk, float]]:
        if not query.strip():
            return []

        candidate_k = top_k * self.candidate_multiplier

        # 1. Dense retrieval
        q_vec = self.embedder.embed_query(query)
        dense_candidates = self.vector_store.search(
            query_vector=q_vec, 
            top_k=candidate_k,
            filter_dict=filter_dict
        )

        # 2. Sparse retrieval
        sparse_candidates = self.bm25.search(
            query=query, 
            top_k=candidate_k
        )

        # 3. Reciprocal Rank Fusion
        fused = self.fusion.reciprocal_rank_fusion(
            ranked_lists=[dense_candidates, sparse_candidates],
            rrf_k=self.rrf_k
        )

        return fused[:top_k]