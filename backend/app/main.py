"""
Entry point of the FastAPI application.

Creates the app, sets up logging, enables CORS for the React frontend,
mounts the v1 API, and turns errors into clean JSON responses.

Run it from the backend/ folder:
    uvicorn app.main:app --reload
"""
import logging
import warnings
from contextlib import asynccontextmanager

# langchain-community prints a "being sunset" notice on import. We still use its
# SQLDatabase/SQLDatabaseToolkit (see app/langchain/), so hide the noise.
warnings.filterwarnings("ignore", message=".*langchain-community.*", category=DeprecationWarning)

import openai  # noqa: E402
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logging import setup_logging

setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Code before `yield` runs once at startup, code after it once at shutdown.
    # Step 2 will open the database connection pool here.
    logger.info("%s v%s starting (%s)", settings.app_name, settings.app_version, settings.environment)
    if not settings.openai_api_key:
        logger.warning("OPENAI_API_KEY is not set: /chat/ask will return 503.")
    if not settings.database_url:
        logger.warning("DATABASE_URL is not set: database endpoints will return 503.")
    yield
    logger.info("%s shutting down", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Ask questions about a PostgreSQL database in plain English (LangChain + OpenAI).",
    lifespan=lifespan,
)

# Let the React dev server (a different origin/port) call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


# ---------- Error handlers: services raise, these translate to HTTP ----------

@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(openai.OpenAIError)
async def openai_error_handler(request: Request, exc: openai.OpenAIError) -> JSONResponse:
    logger.warning("OpenAI error on %s: %s", request.url.path, exc)
    if isinstance(exc, openai.AuthenticationError):
        status, detail = 502, "OpenAI rejected the API key. Check OPENAI_API_KEY in backend/.env."
    elif isinstance(exc, openai.RateLimitError):
        status, detail = 429, "OpenAI rate limit or quota reached. Try again later."
    else:
        status, detail = 502, "The AI service failed. Please try again."
    return JSONResponse(status_code=status, content={"detail": detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Log the full traceback for us, but never leak internals to the client.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


@app.get("/", include_in_schema=False)
def root() -> dict:
    return {"message": f"{settings.app_name} is running. Open /docs for the API docs."}
