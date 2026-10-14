"""
Central configuration management via environment variables.
"""
import os
from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent
    DATA_RAW_DIR: Path = BASE_DIR / "data" / "raw"
    DATA_PROCESSED_DIR: Path = BASE_DIR / "data" / "processed"
    
    # Retrieval
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "system_design_papers")
    RRF_K: int = int(os.getenv("RRF_K", 60))
    TOP_K: int = int(os.getenv("TOP_K", 3))

    # Graph
    ENTITY_SIMILARITY_THRESHOLD: float = float(os.getenv("ENTITY_SIM_THRESHOLD", 0.85))

    # LLM Settings (Optional API integration)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")


settings = Settings()