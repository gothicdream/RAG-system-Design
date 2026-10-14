# TECHNICAL ARCHITECTURE DESIGN REVIEW & SPECIFICATION
## SYSTEM: Production-Scale Multi-Modal RAG & Adaptive Learning Platform
**Target Corpus:** System Design Profiles, AI/ML Research Literature, Enterprise Architectures
**Author:** Principal Infrastructure Architect & Technical Reviewer

---

## 1. Executive Summary
This document specifies the revised, production-ready technical architecture for the AI Knowledge Platform. The platform delivers state-of-the-art Retrieval-Augmented Generation (RAG) and adaptive learning capabilities over a complex PDF corpus. 

### Core Structural Alignments:
* **Primary Document & State Store:** MongoDB (v7.0+) enforces flexible document object management, metadata indexing, session isolation, and educational payload structures, backed by strict application-layer Pydantic validation schemas.
* **Compute Isolation:** Heavily isolated offline ingestion workers decouple resource-intensive multi-column reading layout parsing (**IBM Docling**) and multi-modal architecture vision extraction (**Qwen2-VL**) from the synchronous API presentation layer.
* **Database Consolidation:** Qdrant's unified dense and sparse (BM25-equivalent) multi-vector search arrays eliminate the operational complexity and hardware overhead of maintaining an external OpenSearch cluster.

---

## 2. Architectural KPI & Score Dashboard
* **Architecture Maturity Score:** 9.6 / 10
* **Availability Profile:** Active-Active Gateway with Asynchronous Task Workers
* **Data Consistency:** Bounded Eventual Consistency for Graph/Vector States; Strong Session Consistency for User Operations.

---

## 3. High-Level System Architecture
The platform is segregated into three functional domains: Async Layout Ingestion, Synchronous Scatter-Gather Retrieval, and Core Persistence Systems.

### 3.1 Architecture Topology (ASCII)

```text
                                  +-----------------------+
                                  |   Streamlit Client    |
                                  |  (Chat, Quiz, Voice)  |
                                  +-----------+-----------+
                                              |
                                              | HTTPS / WebSockets
                                              v
                                  +-----------------------+
                                  |   FastAPI Gateway     |
                                  +-----------+-----------+
                                              |
                     +------------------------+------------------------+
                     | (Sync Retrieval Flow)                           | (Async Ingestion)
                     v                                                 v
         +-----------------------+                         +-----------------------+
         | LangGraph Orchestrator|                         |  Celery Task Queue    |
         +-----------+-----------+                         +-----------+-----------+
                     |                                                 |
         +-----------+-----------+                                     |
         | Redis Semantic Cache  |                                     v
         +-----------+-----------+                         +-----------------------+
                     | (Cache Miss)                        | Ingestion Worker Pool |
                     v                                     | (Docling + Qwen2-VL)  |
         +-----------------------+                         +-----------+-----------+
         |    Query Expander     |                                     |
         +-----------+-----------+                                     | Writes Layout,
                     |                                                 | Chunks & Metadata
                     v Scatter-Gather (Parallel)                       v
        +------------+------------+                        +-----------------------+
        |                         |                        |       MongoDB         |
        v                         v                        | (Primary State Store) |
+-------+-------+         +-------+-------+                +-----------+-----------+
| Qdrant DB     |         | Neo4j DB      |                            |
| (Dense+Sparse)|         | (GraphRAG)    |                            | Generates Vectors
+-------+-------+         +-------+-------+                +-----------+-----------+
        |                         |                                    |
        +------------+------------+                        +-----------------------+
                     |                                     | Local Embedding Model |
                     v Gather & Rank                       |     (BGE-M3 / VLM)    |
         +-----------------------+                         +-----------------------+
         | Cross-EncoderReranker |
         +-----------+-----------+
                     |
                     v Top-K Context Blocks
         +-----------------------+
         | Context/Prompt Builder| ---> [ Citations & Mermaid Generator ]
         +-----------+-----------+
                     |
                     v
         +-----------------------+
         |  LLM (Anyscale/Ollama)| ===> (Streaming Markdown Output to Client)
         +-----------------------+




4. End-to-End Data Flow Invariants

4.1 Asynchronous layout Ingestion PipelineUpload & Lifecycle Initialization: The client uploads a technical artifact. The FastAPI Gateway targets the binary to physical storage, and saves an orchestration manifest document to MongoDB (status: "PENDING").Layout-Aware Breakdown: A Celery task worker pulls the job and targets the document via the Docling processing stack. Multi-column structures, text components, headers, and grid tables are separated chronologically.Multi-Modal Feature Conversion: When the layout parser detects an image boundary containing architectural schematics, it passes the cropped visual frame into Qwen2-VL. The model yields a technical text narrative along with operational, working Mermaid.js code.Vector Mapping: Text blocks are routed through a localized BGE-M3 model to execute multi-vector computation (Dense embeddings for conceptual relationships + Sparse arrays for exact lexical token targeting). Matrices are committed directly to Qdrant.Graph Synthesis: Structural metadata entities (e.g., Service, Database, Protocol) are parsed and loaded into Neo4j, maintaining unique pointers linking explicitly back to the MongoDB origin chunk indices.



4.2 Synchronous Parallel Scatter-Gather Retrieval FlowSemantic Interception: Incoming inquiries run a vector match scan across the Redis Semantic Cache. A highly ranked match directly drops back the cached response string.Graph-Context Query Expansion: On a cache miss, LangGraph initiates a lightweight rewrite step, extracting query entities to formulate parallel database query terms.Parallel Scatter Stage:Qdrant Multi-Search: Executes concurrent Dense Vector + Sparse BM25 searches combined via Reciprocal Rank Fusion (RRF).Neo4j Graph-Hop Traversal: Resolves localized 1-to-2 hop relationship structures centered on identified query entities.Gather & Rerank Sorting: Subsystem results are aggregated and evaluated by a local Cross-Encoder Reranker model, dropping lower-signal background data to preserve the target token window budget.Context Aggregation & Streaming Response: The consolidated text blocks, execution diagrams, and granular citations are packaged into prompt templates. The target LLM stream-renders the final dynamic markdown answer back to the websocket client.5. Persistence Tier Data Models (Pydantic Enforced)5.1 MongoDB Document Registry CollectionPythonfrom pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChunkReference(BaseModel):
    chunk_id: str = Field(..., description="UUID matching the structural point ID inside Qdrant")
    index: int
    text_content: str
    page_number: int
    has_diagrams: bool
    mermaid_code: Optional[str] = None
    extracted_entities: List[str] = []

class DocumentMetadata(BaseModel):
    title: str
    authors: List[str]
    source_url: Optional[str] = None
    ingested_at: datetime = Field(default_factory=datetime.utcnow)

class DocumentSchema(BaseModel):
    id: str = Field(..., alias="_id")
    metadata: DocumentMetadata
    status: str = Field("PENDING", regex="^(PENDING|PROCESSING|COMPLETED|FAILED)$")
    file_hash: str
    chunks: List[ChunkReference] = []
5.2 MongoDB User Conversation Memory CollectionPythonclass Citation(BaseModel):
    document_id: str
    page_number: int
    chunk_id: str

class MessageTurn(BaseModel):
    role: str = Field(..., regex="^(user|assistant|system)$")
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    citations: List[Citation] = []

class ConversationSchema(BaseModel):
    id: str = Field(..., alias="_id")
    user_id: str
    session_started: datetime = Field(default_factory=datetime.utcnow)
    turns: List[MessageTurn] = []


6. Target Infrastructure & Technology BlueprintApplication Storage Hub: MongoDB v7.0+ (Indexes on file_hash, status, and chunks.chunk_id).Unified Vector Processing Core: Qdrant v1.9+ (Configured for Hybrid Sparse/Dense Named Vectors).Graph Dependency Engine: Neo4j v5.0+ (APOC plugin activated for optimized graph neighborhood searches).Asynchronous Task Architecture: Celery 5.4 + Redis 

7.2 (Broker).Parsing Framework: IBM Docling Native SDK.Local Vision Stack: Quantized Qwen2-VL-7B-Instruct (Executed via Local vLLM or 4-bit llama.cpp runtime).7. Strategic Deployment & Implementation MilestonesPlaintextPhase 1: Cluster Orchestration & Core Connection Layer
└── Deliverable: Functional docker-compose runtime featuring isolated storage nodes.
└── Exit Criteria: Connection verification scripts pass for Mongo, Qdrant, Neo4j, and Redis.

Phase 2: Local Vision-Parsing Worker Cluster
└── Deliverable: Celery background worker infrastructure incorporating Docling and Qwen2-VL models.
└── Exit Criteria: End-to-end processing of a multi-column PDF with layout extraction and Mermaid outputs.

Phase 3: Hybrid Search Vector Tier Setup
└── Deliverable: Ingestion pipeline extensions targeting Qdrant with dual BGE-M3 vector types.
└── Exit Criteria: RRF-based hybrid dense/sparse search queries execute successfully within <150ms.

Phase 4: Structured Graph RAG Engine
└── Deliverable: Asynchronous entity extraction mapping layout nodes to Neo4j.
└── Exit Criteria: Parallel retrieval combining vector matches and graph neighbor records.

Phase 5: State API Presentation & Testing Suite
└── Deliverable: FastAPI core routes integrated with LangGraph and RAGAS verification pipelines.
└── Exit Criteria: Evaluation scores for faithfulness and answer relevance exceed 0.85 across test datasets.


8. Tactical Risk Mitigation MatrixRisk VectorSystem ImpactMitigation ArchitectureReferential Integrity DriftOrphans created when deleting items from MongoDB while leaving residual data in Qdrant/Neo4j.Implement a Cascading Deletion Hook at the app tier. Purges trigger atomic tasks to clean all peripheral databases before updating MongoDB metadata.CUDA Resource ContentionMultiple ingestion threads causing Vision models to throw Out-Of-Memory (OOM) exceptions.Lock Celery Ingestion to an explicit resource bound (worker_concurrency=1), and invoke torch.cuda.empty_cache() immediately following image analysis tasks.Graph Noise ProliferationDeep academic citations generating massive entity networks that overload context windows.Impose strict search limits (Max Hops = 2) on Neo4j lookup loops, and route graph nodes into the Cross-Encoder filter to drop low-relevance items early.



9. Ingestion Pipeline Verification Code BlueprintPython# Location: tests/test_ingestion_pipeline.py
import pytest
from workers.layout_parser import process_pdf_via_docling
from core.database.mongo_client import get_mongo_db

def test_layout_aware_ingestion_lifecycle():
    # 1. Target a sample layout file containing an architecture block diagram
    sample_pdf_path = "tests/fixtures/system_architecture_sample.pdf"
    
    # 2. Fire the parsing execution via our local worker logic
    processed_doc = process_pdf_via_docling(sample_pdf_path)
    
    # 3. Assert deep layout parsing invariants are met
    assert processed_doc is not None
    assert len(processed_doc.chunks) > 0
    assert any(chunk.page_number > 0 for chunk in processed_doc.chunks)
    
    # 4. Verify Vision model fallback execution and functional Mermaid translation
    diagram_chunks = [c for c in processed_doc.chunks if c.has_diagrams]
    assert len(diagram_chunks) > 0, "Pipeline Error: Failed to isolate visual diagram layout regions."
    assert "graph TD" in diagram_chunks[0].mermaid_code or "graph LR" in diagram_chunks[0].mermaid_code, \
        "Model Error: Output text narrative failed to generate standard structural Mermaid.js code strings."
