"""
FastAPI dependency injection container.
Provides cached singletons of the retriever, graph querier, and answer generator.
"""
from functools import lru_cache
from pathlib import Path
import json

from ingestion.schema import Chunk
from retrieval.embeddings import EmbeddingModel
from retrieval.vector_store import QdrantVectorStore
from retrieval.bm25_search import BM25Retriever
from retrieval.hybrid_retriever import HybridRetriever
from graph.entity_resolution import EntityResolver
from graph.builder import KnowledgeGraphBuilder
from graph.queries import GraphQuerier
from generation.context_builder import ContextBuilder
from generation.answer import AnswerGenerator

# Global singletons
_EMBEDDER = None
_VECTOR_STORE = None
_BM25 = None
_HYBRID_RETRIEVER = None
_GRAPH_QUERIER = None
_ANSWER_GENERATOR = None


def get_system_components(
    chunks_path: str = r"C:\RAG(system design Q&A)\Data\processed_chunks.json",
    graph_path: str = r"C:\RAG(system design Q&A)\Data\knowledge_graph.pkl"
):
    global _EMBEDDER, _VECTOR_STORE, _BM25, _HYBRID_RETRIEVER, _GRAPH_QUERIER, _ANSWER_GENERATOR

    if _HYBRID_RETRIEVER is None:
        print("[*] Initializing System Components...")

        # 1. Load Chunks
        chunks_file = Path(chunks_path)
        if not chunks_file.exists():
            raise FileNotFoundError(f"Chunks file missing: {chunks_path}")
        with open(chunks_file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        chunks = [Chunk(**item) for item in raw_data]

        # 2. Embedding Model
        _EMBEDDER = EmbeddingModel(model_name="sentence-transformers/all-MiniLM-L6-v2")

        # 3. Vector Store
        _VECTOR_STORE = QdrantVectorStore(
            collection_name="system_design_papers",
            dimension=_EMBEDDER.dimension
        )
        texts = [c.text for c in chunks]
        embeddings = _EMBEDDER.embed_texts(texts, batch_size=64, show_progress=False)
        _VECTOR_STORE.add_chunks(chunks, embeddings)

        # 4. BM25
        _BM25 = BM25Retriever(chunks)

        # 5. Hybrid Retriever
        _HYBRID_RETRIEVER = HybridRetriever(
            embedding_model=_EMBEDDER,
            vector_store=_VECTOR_STORE,
            bm25_retriever=_BM25,
            rrf_k=60,
            candidate_multiplier=3
        )

        # 6. Graph Querier
        resolver = EntityResolver(similarity_threshold=0.85)
        kg = KnowledgeGraphBuilder.load(graph_path)
        _GRAPH_QUERIER = GraphQuerier(graph=kg, resolver=resolver)

        # 7. Answer Generator
        ctx_builder = ContextBuilder(max_context_chars=3500)
        _ANSWER_GENERATOR = AnswerGenerator(context_builder=ctx_builder)
        print("[+] All system components loaded successfully.")

    return {
        "retriever": _HYBRID_RETRIEVER,
        "graph_querier": _GRAPH_QUERIER,
        "answer_gen": _ANSWER_GENERATOR,
        "vector_store": _VECTOR_STORE
    }