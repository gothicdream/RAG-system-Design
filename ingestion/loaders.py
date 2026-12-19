"""
Multi-format document loader with graceful fallbacks.
Supports .txt, .md, .pdf, .docx

Handles reading text from multiple file formats (.txt, .md, .pdf, .docx) found in C:\RAG(system design Q&A)\Data.
"""
import os
from pathlib import Path
from typing import List

from ingestion.schema import Document

# Graceful optional imports
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    import docx
except ImportError:
    docx = None


class DocumentLoader:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)

    def _load_txt_or_md(self, file_path: Path) -> str:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def _load_pdf(self, file_path: Path) -> str:
        if PdfReader is None:
            raise ImportError("pypdf is required to read PDF files. Run: pip install pypdf")
        reader = PdfReader(str(file_path))
        pages_text = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text)
        return "\n".join(pages_text)

    def _load_docx(self, file_path: Path) -> str:
        if docx is None:
            raise ImportError("python-docx is required. Run: pip install python-docx")
        doc = docx.Document(str(file_path))
        return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

    def load_file(self, file_path: Path) -> Document:
        ext = file_path.suffix.lower()
        if ext in [".txt", ".md"]:
            content = self._load_txt_or_md(file_path)
        elif ext == ".pdf":
            content = self._load_pdf(file_path)
        elif ext in [".docx", ".doc"]:
            content = self._load_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        meta = {
            "source": str(file_path),
            "filename": file_path.name,
            "extension": ext,
            "file_size_bytes": file_path.stat().st_size
        }
        return Document(text=content, metadata=meta)

    def load_all(self) -> List[Document]:
        supported_extensions = {".txt", ".md", ".pdf", ".docx"}
        documents = []

        if not self.data_dir.exists():
            raise FileNotFoundError(f"Path does not exist: {self.data_dir}")

        for root, _, files in os.walk(self.data_dir):
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() in supported_extensions:
                    try:
                        doc = self.load_file(file_path)
                        if doc.text.strip():
                            documents.append(doc)
                    except Exception as e:
                        print(f"[Warning] Failed to load {file_path}: {e}")
        return documents