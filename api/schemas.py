"""
Pydantic schemas for API request and response models.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., example="How does Dynamo maintain availability and handle failure detection?")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of passages to retrieve")
    enable_graph: bool = Field(default=True, description="Whether to augment retrieval with Knowledge Graph paths")


class Citation(BaseModel):
    source: str
    chunk_id: str
    rrf_score: float


class GraphPathStep(BaseModel):
    source: str
    target: str
    relation: str
    weight: int


class QueryResponse(BaseModel):
    question: str
    answer: str
    citations: List[Citation]
    graph_context: Optional[str] = None
    graph_paths: Optional[List[GraphPathStep]] = None


class GraphPathRequest(BaseModel):
    source_entity: str = Field(..., example="DYNAMO")
    target_entity: str = Field(..., example="CONSISTENCY")


class HealthResponse(BaseModel):
    status: str
    total_vectors: int
    total_graph_nodes: int
    total_graph_edges: int