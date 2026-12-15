"""
Collects every endpoint module into one router. main.py mounts it under /api/v1.
"""
from fastapi import APIRouter

from app.api import chat, database, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router, prefix="/chat")
api_router.include_router(database.router, prefix="/database")
