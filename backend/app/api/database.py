"""Database endpoints: which tables exist and what columns they have."""
from fastapi import APIRouter

from app.schemas.database import SchemaResponse, TablesResponse
from app.services import sql_service

router = APIRouter(tags=["Database"])


@router.get("/tables", response_model=TablesResponse)
def list_tables() -> TablesResponse:
    return TablesResponse(tables=sql_service.list_tables())


@router.get("/schema", response_model=SchemaResponse)
def get_schema() -> SchemaResponse:
    return SchemaResponse(tables=sql_service.get_schema())
