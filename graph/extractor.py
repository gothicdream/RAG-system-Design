"""
Extracts named entities and semantic relationships (triplets) from chunks.
"""
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any, Optional
import re


@dataclass
class Entity:
    name: str
    category: str  # "SYSTEM", "CONCEPT", "PROTOCOL", "METRIC", "AUTHOR"
    chunk_id: str

@dataclass
class Relation:
    source: str
    target: str
    relation_type: str  # "USES", "GUARANTEES", "IMPLEMENTS", "ADDRESSES", etc.
    chunk_id: str


class EntityRelationExtractor:
    KNOWN_SYSTEMS = {
        "dynamo", "cassandra", "kafka", "mapreduce", "gfs", "bigtable",
        "spanner", "zookeeper", "raft", "paxos", "calm", "llm-as-a-judge"
    }
    KNOWN_PROTOCOLS = {
        "gossip", "consistent hashing", "vector clocks", "merkle trees",
        "anti-entropy", "two-phase commit", "quorum", "hinted handoff", "slo", "sla"
    }
    KNOWN_METRICS = {
        "latency", "throughput", "availability", "consistency", "durability", 
        "fault tolerance", "accuracy", "bias"
    }

    RELATION_PATTERNS = [
        (r"(?i)(?:uses|utilizes|employs|relies on)\s+([a-zA-Z0-9_\-\s]{3,30})", "USES"),
        (r"(?i)(?:provides|guarantees|ensures)\s+([a-zA-Z0-9_\-\s]{3,30})", "GUARANTEES"),
        (r"(?i)(?:implements|adopts|applies)\s+([a-zA-Z0-9_\-\s]{3,30})", "IMPLEMENTS"),
        (r"(?i)(?:addresses|solves|mitigates)\s+([a-zA-Z0-9_\-\s]{3,30})", "ADDRESSES"),
        (r"(?i)(?:evaluates|measures|benchmarks)\s+([a-zA-Z0-9_\-\s]{3,30})", "EVALUATES"),
    ]

    def __init__(self, use_spacy: bool = False):
        self.nlp = None
        if use_spacy:
            try:
                import spacy
                self.nlp = spacy.load("en_core_web_sm")
            except Exception:
                self.nlp = None

    def extract_entities(self, text: str, chunk_id: str) -> List[Entity]:
        entities: Dict[str, Entity] = {}
        lower_text = text.lower()

        for sys in self.KNOWN_SYSTEMS:
            if re.search(r"\b" + re.escape(sys) + r"\b", lower_text):
                name = sys.upper() if len(sys) <= 4 else sys.title()
                entities[name] = Entity(name=name, category="SYSTEM", chunk_id=chunk_id)

        for proto in self.KNOWN_PROTOCOLS:
            if re.search(r"\b" + re.escape(proto) + r"\b", lower_text):
                name = proto.title()
                entities[name] = Entity(name=name, category="PROTOCOL", chunk_id=chunk_id)

        for metric in self.KNOWN_METRICS:
            if re.search(r"\b" + re.escape(metric) + r"\b", lower_text):
                name = metric.title()
                entities[name] = Entity(name=name, category="METRIC", chunk_id=chunk_id)

        if self.nlp:
            doc = self.nlp(text[:1000])
            for ent in doc.ents:
                cleaned = ent.text.strip()
                if len(cleaned) > 2 and ent.label_ in ["ORG", "PERSON", "PRODUCT"]:
                    cat = "ORGANIZATION" if ent.label_ == "ORG" else ("AUTHOR" if ent.label_ == "PERSON" else "SYSTEM")
                    if cleaned not in entities:
                        entities[cleaned] = Entity(name=cleaned, category=cat, chunk_id=chunk_id)

        return list(entities.values())

    def extract_relations(self, text: str, chunk_id: str, entities: List[Entity]) -> List[Relation]:
        relations: List[Relation] = []
        if len(entities) < 2:
            return relations

        for pattern, predicate in self.RELATION_PATTERNS:
            matches = re.finditer(pattern, text)
            for m in matches:
                target_phrase = m.group(1).lower().strip()
                for e in entities:
                    if e.name.lower() in target_phrase:
                        start_pos = m.start()
                        preceding_text = text[:start_pos].lower()
                        for potential_subj in entities:
                            if potential_subj.name != e.name and potential_subj.name.lower() in preceding_text:
                                relations.append(Relation(
                                    source=potential_subj.name,
                                    target=e.name,
                                    relation_type=predicate,
                                    chunk_id=chunk_id
                                ))

        if not relations:
            for i in range(len(entities)):
                for j in range(i + 1, min(i + 3, len(entities))):
                    relations.append(Relation(
                        source=entities[i].name,
                        target=entities[j].name,
                        relation_type="CO_OCCURS_WITH",
                        chunk_id=chunk_id
                    ))

        return relations

    def process_chunk(self, chunk_id: str, text: str) -> Tuple[List[Entity], List[Relation]]:
        ents = self.extract_entities(text, chunk_id)
        rels = self.extract_relations(text, chunk_id, ents)
        return ents, rels