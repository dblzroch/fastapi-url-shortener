"""Application settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    DATABASE_URL: str = "sqlite+aiosqlite:///./urlshortener.db"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    BASE_URL: str = "http://localhost:8000"
    QR_CODE_SIZE: int = 200

    model_config = {"env_file": ".env"}


settings = Settings()
