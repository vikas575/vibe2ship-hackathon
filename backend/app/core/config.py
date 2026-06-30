"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable loading."""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./lifesaver.db"

    # LLM Provider: "openai" | "gemini" | "mock"
    LLM_PROVIDER: str = "mock"

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None

    # Google Gemini
    GOOGLE_API_KEY: Optional[str] = None

    # Google OAuth (future)
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None

    # Supabase (future)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Job intervals (seconds)
    INGESTION_INTERVAL_SECONDS: int = 3600  # 1 hour
    PRE_EXECUTION_INTERVAL_SECONDS: int = 600  # 10 minutes

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
