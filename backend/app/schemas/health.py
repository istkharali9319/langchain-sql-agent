"""Pydantic models for the health endpoint's response."""
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    openai_key_configured: bool
    database_connected: bool
