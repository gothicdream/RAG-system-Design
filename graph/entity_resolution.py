"""
Entity resolution and deduplication across multiple papers.
"""
import re
from typing import Dict, Any, Optional
from difflib import SequenceMatcher
from graph.extractor import Entity


class EntityResolver:
    def __init__(self, similarity_threshold: float = 0.85):
        self.similarity_threshold = similarity_threshold
        self.canonical_entities: Dict[str, Dict[str, Any]] = {}
        
        self.alias_dictionary: Dict[str, str] = {
            "amazon dynamo": "DYNAMO",
            "dynamo system": "DYNAMO",
            "dynamo store": "DYNAMO",
            "vector clock": "VECTOR_CLOCKS",
            "vector clocks": "VECTOR_CLOCKS",
            "consistent hash": "CONSISTENT_HASHING",
            "consistent hashing": "CONSISTENT_HASHING",
            "consistent hashing ring": "CONSISTENT_HASHING",
            "merkle tree": "MERKLE_TREES",
            "merkle trees": "MERKLE_TREES",
            "gossip": "GOSSIP_PROTOCOL",
            "gossip protocol": "GOSSIP_PROTOCOL",
            "hinted handoff": "HINTED_HANDOFF",
            "anti entropy": "ANTI_ENTROPY",
            "anti-entropy": "ANTI_ENTROPY",
            "llm as a judge": "LLM_AS_A_JUDGE",
            "llm-as-a-judge": "LLM_AS_A_JUDGE",
        }

    @staticmethod
    def _clean_mention(name: str) -> str:
        cleaned = re.sub(r"^(the|an|a)\s+", "", name.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"[\"'\(\)\[\]]", "", cleaned)
        return cleaned.strip()

    @staticmethod
    def _string_similarity(a: str, b: str) -> float:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def resolve(self, entity: Entity) -> str:
        cleaned = self._clean_mention(entity.name)
        lower_cleaned = cleaned.lower()

        if lower_cleaned in self.alias_dictionary:
            canonical_id = self.alias_dictionary[lower_cleaned]
            self._register(canonical_id, entity)
            return canonical_id

        for canonical_id, data in self.canonical_entities.items():
            sim = max(
                self._string_similarity(lower_cleaned, canonical_id.lower()),
                max((self._string_similarity(lower_cleaned, m.lower()) for m in data["mentions"]), default=0.0)
            )
            if sim >= self.similarity_threshold:
                self._register(canonical_id, entity)
                return canonical_id

        new_canonical_id = re.sub(r"\s+", "_", cleaned).upper()
        self._register(new_canonical_id, entity)
        return new_canonical_id

    def _register(self, canonical_id: str, entity: Entity) -> None:
        if canonical_id not in self.canonical_entities:
            self.canonical_entities[canonical_id] = {
                "canonical_id": canonical_id,
                "display_name": entity.name,
                "category": entity.category,
                "mentions": set(),
                "chunk_ids": set()
            }
        self.canonical_entities[canonical_id]["mentions"].add(entity.name)
        self.canonical_entities[canonical_id]["chunk_ids"].add(entity.chunk_id)

    def get_canonical_node_data(self, canonical_id: str) -> Optional[Dict[str, Any]]:
        if canonical_id in self.canonical_entities:
            data = dict(self.canonical_entities[canonical_id])
            data["mentions"] = list(data["mentions"])
            data["chunk_ids"] = list(data["chunk_ids"])
            return data
        return None