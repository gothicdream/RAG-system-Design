from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, field

# Re-use Chunk contract
@dataclass
class Chunk:
    chunk_id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContextBuilder:
    def __init__(self, max_context_chars: int = 4000):
        """
        max_context_chars: Character budget for the context window (~1000 tokens).
        Prevents context overflow and optimizes generation latency.
        """
        self.max_context_chars = max_context_chars

    def build_context(
        self,
        retrieved_chunks: List[Tuple[Chunk, float]],
        graph_context: str = ""
    ) -> str:
        """
        Synthesizes top hybrid-retrieved text passages and
        graph reasoning paths into a unified prompt payload.
        """
        context_sections = []
        current_char_count = 0

        # Section A: Unstructured Text Evidence from Hybrid Retrieval
        context_sections.append("=== PRIMARY SOURCE PASSAGES (HYBRID RETRIEVAL) ===")

        for rank, (chunk, score) in enumerate(retrieved_chunks, 1):
            doc_name = chunk.metadata.get("filename", "Unknown Document")
            chunk_idx = chunk.metadata.get("chunk_index", "N/A")
            chunk_id = chunk.chunk_id

            header = f"\n[Passage {rank} | Source: {doc_name} | Chunk #{chunk_idx} | ID: {chunk_id}]"
            content = f"\n{chunk.text.strip()}\n"

            section_length = len(header) + len(content)

            # Enforce strict character budget
            if current_char_count + section_length > self.max_context_chars:
                break

            context_sections.append(header)
            context_sections.append(content)
            current_char_count += section_length

        # Section B: Structured Knowledge Graph Reasoning Context
        if graph_context.strip():
            graph_header = "\n=== KNOWLEDGE GRAPH RELATIONSHIPS (GRAPH-RAG) ==="
            context_sections.append(graph_header)
            context_sections.append(graph_context.strip())

        return "\n".join(context_sections)