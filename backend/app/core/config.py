"""
App settings, loaded once from environment variables / the backend/.env file.

Every other module imports `settings` from here instead of reading os.environ
directly, so all configuration lives in one place and is type-checked by
Pydantic.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ folder (this file is backend/app/core/config.py). An absolute path
# means .env is found no matter which folder you start uvicorn from.
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # --- General ---
    app_name: str = "AI SQL Assistant"
    app_version: str = "0.2.0"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # --- OpenAI ---
    # Optional so the app still starts without a key; AI endpoints will return
    # a clear 503 error instead.
    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4o-mini"

    # --- PostgreSQL ---
    # The app connects as a READ-ONLY role. The admin URL is used only by
    # scripts/setup_database.py, never by the running API.
    database_url: str | None = None
    admin_database_url: str | None = None

    # --- SQL safety limits ---
    # The only tables the AI may see or query (also enforced by GRANTs in Postgres).
    allowed_tables: list[str] = ["departments", "employees"]
    sql_max_rows: int = 100        # results are capped with LIMIT
    sql_timeout_seconds: int = 10  # PostgreSQL cancels slower queries

    # --- Conversation ---
    max_history_turns: int = 6     # previous Q&A pairs sent to the AI as context

    # --- CORS: frontend URL(s) allowed to call this API (Vite dev server) ---
    cors_origins: list[str] = ["http://localhost:5191"]

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unknown keys in .env instead of crashing
    )


@lru_cache
def get_settings() -> Settings:
    # lru_cache = build Settings once, then reuse the same object everywhere.
    return Settings()


settings = get_settings()
