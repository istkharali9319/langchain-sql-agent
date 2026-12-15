"""Chat endpoints: ask a question, read a conversation's history."""
from fastapi import APIRouter

from app.schemas.chat import ChatHistoryResponse, ChatRequest, ChatResponse
from app.services import agent_service

router = APIRouter(tags=["Chat"])


# Plain `def` (not async): FastAPI runs it in a worker thread, so the slow,
# blocking agent call doesn't freeze the server for other requests.
@router.post("/ask", response_model=ChatResponse)
def ask_question(request: ChatRequest) -> ChatResponse:
    return agent_service.ask(request.question.strip(), request.session_id)


@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
def chat_history(session_id: str) -> ChatHistoryResponse:
    return ChatHistoryResponse(session_id=session_id, messages=agent_service.get_history(session_id))
