"""
Chat orchestration: conversation history + agent + safe execution.

ask() flow:
  1. find (or create) the conversation for session_id
  2. turn previous turns into LangChain messages (conversation history)
  3. run the agent -> structured SQLAnswer(answer, sql, explanation)
  4. re-run the final SQL through sql_service (validated, read-only) to get
     the full rows for the results table
  5. save the turn in history and return it

History is kept in memory: it is lost when the server restarts, which is fine
for learning. A database table or Redis would replace ChatHistoryStore later.
"""
import logging
import threading
import time
import uuid
from collections import OrderedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage

from app.core.config import settings
from app.core.exceptions import AppError, NotFoundError
from app.langchain.agent import SQLAnswer, get_sql_agent
from app.langchain.sql_tools import run_sql_query
from app.schemas.chat import ChatMessage, ChatResponse
from app.services import sql_service

logger = logging.getLogger(__name__)

MAX_SESSIONS = 500  # oldest conversations are dropped beyond this


class ChatHistoryStore:
    """Thread-safe, in-memory {session_id: [ChatMessage, ...]}."""

    def __init__(self) -> None:
        self._sessions: OrderedDict[str, list[ChatMessage]] = OrderedDict()
        self._lock = threading.Lock()

    def exists(self, session_id: str) -> bool:
        with self._lock:
            return session_id in self._sessions

    def get(self, session_id: str) -> list[ChatMessage]:
        with self._lock:
            if session_id not in self._sessions:
                raise NotFoundError("Conversation not found. It may have expired after a server restart.")
            return list(self._sessions[session_id])

    def append(self, session_id: str, *messages: ChatMessage) -> None:
        with self._lock:
            self._sessions.setdefault(session_id, []).extend(messages)
            self._sessions.move_to_end(session_id)
            while len(self._sessions) > MAX_SESSIONS:
                self._sessions.popitem(last=False)


history_store = ChatHistoryStore()


def _to_langchain_messages(history: list[ChatMessage]) -> list[BaseMessage]:
    """Previous turns -> messages the LLM understands. We include the SQL so follow-ups can reuse it."""
    recent = history[-settings.max_history_turns * 2 :]
    messages: list[BaseMessage] = []
    for msg in recent:
        if msg.role == "user":
            messages.append(HumanMessage(msg.content))
        else:
            text = msg.content
            if msg.sql:
                text += f"\n\nSQL used:\n{msg.sql}"
            messages.append(AIMessage(text))
    return messages


def _ran_query_tool(new_messages: list[BaseMessage]) -> bool:
    return any(isinstance(m, ToolMessage) and m.name == run_sql_query.name for m in new_messages)


def _run_agent(messages: list[BaseMessage]) -> SQLAnswer:
    """Invoke the agent; if it wrote SQL without running it (answering from memory), retry once."""
    agent = get_sql_agent()
    result = agent.invoke({"messages": messages}, config={"recursion_limit": 20})
    answer: SQLAnswer = result["structured_response"]

    if answer.sql and not _ran_query_tool(result["messages"][len(messages) :]):
        logger.warning("Agent answered without running its SQL; retrying once")
        reminder = HumanMessage(
            "You did not run the query. Run your SQL with run_sql_query now and answer "
            "only from the rows it returns."
        )
        result = agent.invoke({"messages": [*messages, reminder]}, config={"recursion_limit": 20})
        answer = result["structured_response"]
    return answer


def ask(question: str, session_id: str | None) -> ChatResponse:
    # Unknown id (e.g. server restarted): start a fresh conversation.
    if not session_id or not history_store.exists(session_id):
        session_id = str(uuid.uuid4())
        history: list[ChatMessage] = []
    else:
        history = history_store.get(session_id)

    messages = [*_to_langchain_messages(history), HumanMessage(question)]

    started = time.perf_counter()
    logger.info("Question [%s]: %s", session_id[:8], question)
    answer = _run_agent(messages)
    logger.info("Agent done in %.1fs; SQL: %s", time.perf_counter() - started, (answer.sql or "-").replace("\n", " "))

    response = ChatResponse(session_id=session_id, answer=answer.answer, explanation=answer.explanation)
    if answer.sql:
        try:
            query = sql_service.run_query(answer.sql)
            response.sql = query.sql
            response.columns = query.columns
            response.rows = query.rows
            response.row_count = query.row_count
            response.truncated = query.truncated
        except AppError as e:
            # Rare: the agent's final SQL differs from what it successfully ran.
            logger.warning("Final SQL failed on re-run: %s", e.message)
            response.sql = answer.sql
            response.answer += f"\n\n(Note: the final query could not be run: {e.message})"

    history_store.append(
        session_id,
        ChatMessage(role="user", content=question),
        ChatMessage(role="assistant", content=response.answer, **response.model_dump(exclude={"session_id", "answer"})),
    )
    return response


def get_history(session_id: str) -> list[ChatMessage]:
    return history_store.get(session_id)
