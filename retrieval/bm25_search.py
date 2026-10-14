"""
Lexical sparse keyword search using BM25 Okapi.
"""
import re
from typing import List, Tuple
from rank_bm25 import BM25Okapi
from ingestion.schema import Chunk


class BM25Retriever:
    def __init__(self, chunks: List[Chunk]):
        self.chunks = chunks
        print(f"[*] Building BM25 index for {len(chunks)} chunks...")
        self.tokenized_corpus = [self._tokenize(c.text) for c in chunks]
        self.bm25 = BM25Okapi(self.tokenized_corpus)
        print(f"[+] BM25 index built successfully.")

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return re.findall(r"\w+", text.lower())

    def search(self, query: str, top_k: int = 5) -> List[Tuple[Chunk, float]]:
        if not query.strip() or not self.chunks:
            return []

        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        results: List[Tuple[Chunk, float]] = []
        for idx in top_indices:
            score = float(scores[idx])
            if score > 0.0:
                results.append((self.chunks[idx], score))

        return results