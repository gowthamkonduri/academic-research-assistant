from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# app required env confiuurations
class AppSettings(BaseSettings):
    environment: str = Field(default="local", description="dev, staging, or prod")

    # in prod instead of * we should config fronend domain 
    allowed_origins: List[str] = Field(default=["*"], description="Allowed CORS origins")

    # madatory keys needed for application to start.
    openai_api_key: str = Field(..., description="Required for embeddings and generation")
    openai_model: str = Field(default="gpt-3.5-turbo", description="Model ID for generation")
    pinecone_api_key: str = Field(..., description="Required for vector storage")
    pinecone_env: str = Field(default="us-west-2", description="Pinecone region")
    pinecone_index_name: str = Field(default="ai-assistant", description="Target index")
    log_level: str = Field(default="INFO", description="DEBUG, INFO, WARNING, ERROR")

    # RAG parameters
    relevance_threshold: float = Field(
        default=0.45, 
        ge=0.0, 
        le=1.0, 
        description="Minimum similarity score to accept an answer"
    )
    top_k_retrieval: int = Field(
        default=4, 
        ge=1, 
        le=20, 
        description="Number of chunks to retrieve"
    )

    # data ingestion file path ---
    data_root: Path = Field(
        default=Path("../referenceDocuments"),
        description="Path to source PDFs"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False 
    )

    @field_validator("data_root")
    @classmethod
    def resolve_data_root(cls, v: Path) -> Path:
        """
        Auto-resolve the path. If the env var points to a non-existent 
        folder, we try to detect if we are in Docker.
        """
        # Docker standard path
        docker_path = Path("/referenceDocuments")
        
        if v.exists():
            return v.resolve()
        elif docker_path.exists():
            return docker_path
        
        # If neither exists, we don't crash yet, but warn. 
        # (Allows app to start even if data folder is missing, which is useful for testing)
        return v


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Singleton pattern for settings loading."""
    return AppSettings()