"""
Multi-hop shortest path and neighborhood graph traversals.
"""
import networkx as nx
from typing import List, Dict, Any, Optional
import itertools

from graph.entity_resolution import EntityResolver


class GraphQuerier:
    def __init__(self, graph: nx.DiGraph, resolver: EntityResolver):
        self.graph = graph
        self.resolver = resolver

    def find_shortest_path(self, source_entity: str, target_entity: str) -> Optional[List[Dict[str, Any]]]:
        src = source_entity.upper().replace(" ", "_")
        dst = target_entity.upper().replace(" ", "_")

        if not self.graph.has_node(src) or not self.graph.has_node(dst):
            return None

        try:
            undirected_g = self.graph.to_undirected()
            node_path = nx.shortest_path(undirected_g, source=src, target=dst)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

        path_triplets = []
        for i in range(len(node_path) - 1):
            u, v = node_path[i], node_path[i + 1]
            if self.graph.has_edge(u, v):
                edge_data = self.graph[u][v]
                path_triplets.append({
                    "source": u,
                    "target": v,
                    "relation": edge_data.get("relation_type", "RELATED_TO"),
                    "weight": edge_data.get("weight", 1)
                })
            else:
                edge_data = self.graph[v][u]
                path_triplets.append({
                    "source": v,
                    "target": u,
                    "relation": f"INVERSE_{edge_data.get('relation_type', 'RELATED_TO')}",
                    "weight": edge_data.get("weight", 1)
                })

        return path_triplets

    def get_entity_neighborhood(self, entity_name: str, max_neighbors: int = 5) -> List[Dict[str, Any]]:
        canon_id = entity_name.upper().replace(" ", "_")
        if not self.graph.has_node(canon_id):
            return []

        neighbors = []
        for succ in self.graph.successors(canon_id):
            edge = self.graph[canon_id][succ]
            neighbors.append({
                "source": canon_id,
                "target": succ,
                "relation": edge.get("relation_type", "RELATED_TO"),
                "weight": edge.get("weight", 1),
                "target_category": self.graph.nodes[succ].get("category", "UNKNOWN")
            })

        for pred in self.graph.predecessors(canon_id):
            edge = self.graph[pred][canon_id]
            neighbors.append({
                "source": pred,
                "target": canon_id,
                "relation": edge.get("relation_type", "RELATED_TO"),
                "weight": edge.get("weight", 1),
                "target_category": self.graph.nodes[pred].get("category", "UNKNOWN")
            })

        neighbors.sort(key=lambda x: x["weight"], reverse=True)
        return neighbors[:max_neighbors]

    def extract_graph_context(self, query: str) -> str:
        query_upper = query.upper()
        detected_nodes = [
            node for node in self.graph.nodes
            if node in query_upper or node.replace("_", " ") in query_upper
        ]

        if not detected_nodes:
            return ""

        context_lines = ["--- KNOWLEDGE GRAPH REASONING CONTEXT ---"]

        if len(detected_nodes) >= 2:
            context_lines.append("[Entity Reasoning Paths]")
            for u, v in itertools.combinations(detected_nodes[:3], 2):
                path = self.find_shortest_path(u, v)
                if path:
                    path_str = " -> ".join([f"({step['source']}) -[{step['relation']}]-> ({step['target']})" for step in path])
                    context_lines.append(f"  * {path_str}")

        context_lines.append("\n[Connected Entity Neighborhoods]")
        for node in detected_nodes[:2]:
            neighbors = self.get_entity_neighborhood(node, max_neighbors=4)
            for n in neighbors:
                context_lines.append(
                    f"  * ({n['source']}) --[{n['relation']}]--> ({n['target']}) [Frequency: {n['weight']}]"
                )

        return "\n".join(context_lines)