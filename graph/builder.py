"""
Knowledge Graph Construction using NetworkX.
"""
import networkx as nx
import pickle
from pathlib import Path
from typing import List

from ingestion.schema import Chunk
from graph.extractor import Entity, EntityRelationExtractor
from graph.entity_resolution import EntityResolver


class KnowledgeGraphBuilder:
    def __init__(
        self,
        extractor: EntityRelationExtractor,
        resolver: EntityResolver
    ):
        self.extractor = extractor
        self.resolver = resolver
        self.graph = nx.DiGraph()

    def build_from_chunks(self, chunks: List[Chunk], verbose: bool = True) -> nx.DiGraph:
        if verbose:
            print(f"[*] Constructing Knowledge Graph from {len(chunks)} chunks...")

        total_extracted_ents = 0
        total_extracted_rels = 0

        for idx, chunk in enumerate(chunks):
            ents, rels = self.extractor.process_chunk(chunk.chunk_id, chunk.text)
            total_extracted_ents += len(ents)
            total_extracted_rels += len(rels)

            for ent in ents:
                canonical_id = self.resolver.resolve(ent)
                node_data = self.resolver.get_canonical_node_data(canonical_id)

                if not self.graph.has_node(canonical_id):
                    self.graph.add_node(
                        canonical_id,
                        label=canonical_id,
                        display_name=node_data["display_name"],
                        category=node_data["category"],
                        mentions=set(node_data["mentions"]),
                        chunk_ids=set(node_data["chunk_ids"])
                    )
                else:
                    self.graph.nodes[canonical_id]["chunk_ids"].add(chunk.chunk_id)
                    current_mentions = self.graph.nodes[canonical_id]["mentions"]
                    if isinstance(current_mentions, set):
                        current_mentions.update(node_data["mentions"])
                    else:
                        self.graph.nodes[canonical_id]["mentions"] = set(current_mentions).union(node_data["mentions"])

            for rel in rels:
                src_ent = Entity(name=rel.source, category="UNKNOWN", chunk_id=chunk.chunk_id)
                dst_ent = Entity(name=rel.target, category="UNKNOWN", chunk_id=chunk.chunk_id)
                
                src_canon = self.resolver.resolve(src_ent)
                dst_canon = self.resolver.resolve(dst_ent)

                if src_canon == dst_canon:
                    continue

                if self.graph.has_edge(src_canon, dst_canon):
                    self.graph[src_canon][dst_canon]["weight"] += 1
                    self.graph[src_canon][dst_canon]["chunk_ids"].add(chunk.chunk_id)
                else:
                    self.graph.add_edge(
                        src_canon,
                        dst_canon,
                        relation_type=rel.relation_type,
                        weight=1,
                        chunk_ids={chunk.chunk_id}
                    )

        if verbose:
            print("=" * 60)
            print("--- KNOWLEDGE GRAPH CONSTRUCTION SUMMARY ---")
            print(f"Total Nodes (Canonical Entities) : {self.graph.number_of_nodes()}")
            print(f"Total Edges (Relationships)      : {self.graph.number_of_edges()}")
            print(f"Total Entity Mentions Extracted  : {total_extracted_ents}")
            print(f"Total Relations Processed        : {total_extracted_rels}")
            print("=" * 60)

        return self.graph

    def save(self, filepath: str) -> None:
        out_path = Path(filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "wb") as f:
            pickle.dump(self.graph, f)
        print(f"[+] Knowledge Graph successfully saved to: {out_path.resolve()}")

    @classmethod
    def load(cls, filepath: str) -> nx.DiGraph:
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Graph file not found: {path}")
        with open(path, "rb") as f:
            G = pickle.load(f)
        print(f"[+] Loaded Knowledge Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")
        return G