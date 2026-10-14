"""
Data contracts for documents and chunks.
"""
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Document:
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Chunk:
    chunk_id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)