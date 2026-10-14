"""
Reciprocal Rank Fusion (RRF) for hybrid retrieval ranking.
Formula: score(d) = sum( 1 / (k + rank(d)) )
"""
from typing import List, Tuple, Dict
from collections import defaultdict
from ingestion.schema import Chunk


class RankFusion:
    @staticmethod
    def reciprocal_rank_fusion(
        ranked_lists: List[List[Tuple[Chunk, float]]],
        rrf_k: int = 60
    ) -> List[Tuple[Chunk, float]]:
        rrf_scores: Dict[str, float] = defaultdict(float)
        chunk_lookup: Dict[str, Chunk] = {}

        for result_list in ranked_lists:
            for rank_0_based, (chunk, _) in enumerate(result_list):
                rank_1_based = rank_0_based + 1
                chunk_id = chunk.chunk_id
                
                if chunk_id not in chunk_lookup:
                    chunk_lookup[chunk_id] = chunk
                
                rrf_scores[chunk_id] += 1.0 / (rrf_k + rank_1_based)

        sorted_chunk_ids = sorted(
            rrf_scores.keys(), 
            key=lambda cid: rrf_scores[cid], 
            reverse=True
        )

        return [(chunk_lookup[cid], rrf_scores[cid]) for cid in sorted_chunk_ids]