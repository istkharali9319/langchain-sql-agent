"""
The SQL agent: an LLM that can call our SQL tools in a loop until it can answer.

LangChain concepts used here:
- Chat Model (ChatOpenAI): the LLM, called with a list of messages.
- Agent (create_agent): runs the loop
      LLM -> "call tool X with args" -> run tool -> result back to LLM -> ...
  until the LLM stops calling tools and gives a final answer.
- Structured Output (response_format): instead of free text, the final answer
  must fill our Pydantic model SQLAnswer, so we reliably get `answer`, `sql`
  and `explanation` as separate fields.
"""
import logging
from functools import lru_cache

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.langchain.database import get_sql_database
from app.langchain.prompts import build_system_prompt
from app.langchain.sql_tools import build_sql_tools

logger = logging.getLogger(__name__)


class SQLAnswer(BaseModel):
    """The agent's final, structured answer."""

    answer: str = Field(description="Short, friendly answer to the user's question in plain English.")
    sql: str | None = Field(default=None, description="The final SELECT query that was run, or null.")
    explanation: str | None = Field(
        default=None, description="Step-by-step explanation of the SQL for a beginner, or null."
    )


def get_chat_model() -> ChatOpenAI:
    if not settings.openai_api_key:
        raise ServiceUnavailableError("OPENAI_API_KEY is not set in backend/.env.")
    return ChatOpenAI(
        model=settings.openai_chat_model,
        api_key=settings.openai_api_key,
        temperature=0,  # deterministic: same question -> same SQL
        timeout=60,
        max_retries=2,
    )


@lru_cache
def get_sql_agent():
    """Build the agent once and reuse it (it holds no per-user state)."""
    llm = get_chat_model()
    db = get_sql_database()
    agent = create_agent(
        model=llm,
        tools=build_sql_tools(llm),
        system_prompt=build_system_prompt(
            dialect=db.dialect,
            tables=settings.allowed_tables,
            max_rows=settings.sql_max_rows,
        ),
        response_format=SQLAnswer,
    )
    logger.info("SQL agent ready (model=%s)", settings.openai_chat_model)
    return agent
