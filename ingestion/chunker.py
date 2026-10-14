"""
Recursive Character Text Splitting with Sliding-Window Overlap.
Preserves paragraph, line, and sentence boundaries.
"""
from typing import List

class RecursiveChunker:
    def __init__(
        self, 
        chunk_size: int = 1000, 
        chunk_overlap: int = 150,
        separators: List[str] = None
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or ["\n\n", "\n", ". ", " ", ""]

    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        final_pieces = []
        separator = separators[-1]
        new_separators = []

        for i, sep in enumerate(separators):
            if sep == "" or sep in text:
                separator = sep
                new_separators = separators[i + 1:]
                break

        splits = text.split(separator) if separator != "" else list(text)

        good_splits = []
        for s in splits:
            if not s:
                continue
            piece = s if not good_splits else (separator + s if separator != "" else s)
            current_len = sum(len(x) for x in good_splits) + len(piece)
            
            if current_len < self.chunk_size:
                good_splits.append(piece)
            else:
                if good_splits:
                    merged = "".join(good_splits).strip()
                    if merged:
                        final_pieces.append(merged)
                    good_splits = []
                
                if len(s) > self.chunk_size and new_separators:
                    final_pieces.extend(self._split_text(s, new_separators))
                else:
                    good_splits.append(s)

        if good_splits:
            merged = "".join(good_splits).strip()
            if merged:
                final_pieces.append(merged)

        return final_pieces

    def chunk_text(self, text: str) -> List[str]:
        if not text:
            return []

        raw_pieces = self._split_text(text, self.separators)
        chunks = []
        current_chunk = []
        current_length = 0

        for piece in raw_pieces:
            piece_len = len(piece)

            if current_length + piece_len > self.chunk_size:
                if current_chunk:
                    chunk_str = " ".join(current_chunk).strip()
                    if chunk_str:
                        chunks.append(chunk_str)

                    overlap_pieces = []
                    overlap_len = 0
                    for p in reversed(current_chunk):
                        if overlap_len + len(p) <= self.chunk_overlap:
                            overlap_pieces.insert(0, p)
                            overlap_len += len(p)
                        else:
                            break
                    current_chunk = overlap_pieces
                    current_length = overlap_len

            current_chunk.append(piece)
            current_length += piece_len

        if current_chunk:
            chunk_str = " ".join(current_chunk).strip()
            if chunk_str:
                chunks.append(chunk_str)

        return chunks