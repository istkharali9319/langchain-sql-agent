"""Request/response models for the chat endpoints (must match frontend/src/services/api.js)."""
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000, examples=["Show the top 5 highest-paid employees."])
    session_id: str | None = Field(default=None, description="Omit to start a new conversation.")


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sql: str | None = None
    explanation: str | None = None
    columns: list[str] = []
    rows: list[list[Any]] = []
    row_count: int = 0
    truncated: bool = False


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    sql: str | None = None
    explanation: str | None = None
    columns: list[str] = []
    rows: list[list[Any]] = []
    row_count: int = 0
    truncated: bool = False


class ChatHistoryResponse(BaseModel):
    session_id: str
    messages: list[ChatMessage]
