"""
FastAPI HTTP route definitions.
"""
from fastapi import APIRouter, Depends, HTTPException
from api.schemas import QueryRequest, QueryResponse, Citation, GraphPathRequest, HealthResponse
from api.dependencies import get_system_components

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check(deps=Depends(get_system_components)):
    return HealthResponse(
        status="healthy",
        total_vectors=deps["retriever"].vector_store.client.count("system_design_papers").count,
        total_graph_nodes=deps["graph_querier"].graph.number_of_nodes(),
        total_graph_edges=deps["graph_querier"].graph.number_of_edges()
    )


@router.post("/query", response_model=QueryResponse)
def query_system(req: QueryRequest, deps=Depends(get_system_components)):
    retriever = deps["retriever"]
    graph_querier = deps["graph_querier"]
    answer_gen = deps["answer_gen"]

    # 1. Hybrid Retrieval
    top_chunks = retriever.retrieve(query=req.question, top_k=req.top_k)

    # 2. Graph Reasoning (optional toggle)
    graph_context = ""
    if req.enable_graph:
        graph_context = graph_querier.extract_graph_context(req.question)

    # 3. Generation
    res = answer_gen.generate(
        question=req.question,
        retrieved_chunks=top_chunks,
        graph_context=graph_context
    )

    citations = [
        Citation(source=c["source"], chunk_id=c["chunk_id"], rrf_score=c["rrf_score"])
        for c in res["citations"]
    ]

    return QueryResponse(
        question=req.question,
        answer=res["answer"],
        citations=citations,
        graph_context=graph_context if req.enable_graph else None
    )


@router.post("/graph/path")
def find_graph_path(req: GraphPathRequest, deps=Depends(get_system_components)):
    path = deps["graph_querier"].find_shortest_path(req.source_entity, req.target_entity)
    if not path:
        raise HTTPException(status_code=404, detail="No semantic path found between the specified entities.")
    return {"path": path}