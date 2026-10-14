"""
Ingestion Pipeline Facade.
"""
import time
from typing import List

from ingestion.schema import Chunk
from ingestion.loaders import DocumentLoader
from ingestion.cleaner import TextCleaner
from ingestion.chunker import RecursiveChunker
from ingestion.metadata import MetadataEnricher

class IngestionPipeline:
    def __init__(
        self,
        data_dir: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 150
    ):
        self.data_dir = data_dir
        self.loader = DocumentLoader(data_dir=data_dir)
        self.cleaner = TextCleaner()
        self.chunker = RecursiveChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.enricher = MetadataEnricher()

    def run(self, verbose: bool = True) -> List[Chunk]:
        start_time = time.time()
        if verbose:
            print(f"[*] Starting ingestion pipeline for directory: {self.data_dir}")

        docs = self.loader.load_all()
        if verbose:
            print(f"[+] Loaded {len(docs)} documents successfully.")

        all_chunks: List[Chunk] = []
        total_raw_chars = 0
        total_clean_chars = 0

        for i, doc in enumerate(docs):
            doc_name = doc.metadata.get("filename", f"doc_{i}")
            raw_text = doc.text
            total_raw_chars += len(raw_text)

            cleaned_text = self.cleaner.clean(raw_text)
            total_clean_chars += len(cleaned_text)

            if not cleaned_text:
                if verbose:
                    print(f"[!] Skipping empty document after cleaning: {doc_name}")
                continue

            raw_splits = self.chunker.chunk_text(cleaned_text)
            doc_chunks = self.enricher.enrich(
                raw_chunks=raw_splits,
                parent_metadata=doc.metadata
            )
            all_chunks.extend(doc_chunks)

        elapsed = time.time() - start_time
        if verbose:
            print("\n" + "=" * 50)
            print("--- INGESTION PIPELINE SUMMARY ---")
            print(f"Total documents processed : {len(docs)}")
            print(f"Total raw characters      : {total_raw_chars:,}")
            print(f"Total cleaned characters  : {total_clean_chars:,}")
            print(f"Noise reduction           : {total_raw_chars - total_clean_chars:,} chars removed")
            print(f"Total chunks produced     : {len(all_chunks):,}")
            print(f"Processing time           : {elapsed:.2f} seconds")
            print("=" * 50 + "\n")

        return all_chunks