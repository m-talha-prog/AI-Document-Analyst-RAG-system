from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_file_size_mb: int = 20
    chunk_size_words: int = 900
    chunk_overlap_words: int = 150
    top_k: int = 5
    relevance_threshold: float = 0.35
    cors_origins: str = "http://localhost:5173"
    database_url: str = "sqlite:///./data/document_analyst.db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
