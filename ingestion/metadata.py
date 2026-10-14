"""
Metadata enrichment and idempotent chunk ID generation.
"""
import hashlib
from typing import List, Dict, Any
from ingestion.schema import Chunk

class MetadataEnricher:
    @staticmethod
    def generate_chunk_id(source_path: str, chunk_index: int, text: str) -> str:
        signature = f"{source_path}:{chunk_index}:{text[:64]}"
        return hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]

    @classmethod
    def enrich(
        cls, 
        raw_chunks: List[str], 
        parent_metadata: Dict[str, Any]
    ) -> List[Chunk]:
        enriched_chunks: List[Chunk] = []
        source = parent_metadata.get("source", "unknown")

        for idx, text in enumerate(raw_chunks):
            chunk_id = cls.generate_chunk_id(source, idx, text)
            meta = dict(parent_metadata)
            meta.update({
                "chunk_id": chunk_id,
                "chunk_index": idx,
                "total_chunks": len(raw_chunks),
                "char_length": len(text),
                "word_count": len(text.split()),
            })

            enriched_chunks.append(Chunk(
                chunk_id=chunk_id,
                text=text,
                metadata=meta
            ))

        return enriched_chunks