"""
Application configuration loaded from environment variables.
Uses pydantic-settings for type-safe config management.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with sensible defaults for development."""

    # Database — defaults to SQLite for zero-config demo; set env var for PostgreSQL
    database_url: str = "sqlite+aiosqlite:///./ncrna.db"
    database_url_sync: str = "sqlite:///./ncrna.db"

    # App
    app_name: str = "Forest Tree ncRNA Database"
    debug: bool = False
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost"]

    # Pagination defaults
    default_page_size: int = 20
    max_page_size: int = 100

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
