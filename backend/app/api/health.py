"""GET /api/v1/health: a quick "is the API alive?" check."""
from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse
from app.services import sql_service

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    db_ok = bool(settings.database_url) and sql_service.check_connection()
    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        # Only report *whether* a key exists, never the key itself.
        openai_key_configured=bool(settings.openai_api_key),
        database_connected=db_ok,
    )
