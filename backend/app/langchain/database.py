"""
Database connections: one SQLAlchemy engine, plus LangChain's SQLDatabase wrapper.

LangChain concept: SQLDatabase
    A thin wrapper around a SQLAlchemy engine that knows how to describe the
    database to an LLM: table names, CREATE TABLE statements and a few sample
    rows (get_table_info). The LLM needs that description to write correct SQL.
    `include_tables` limits what it can see to our approved tables.
"""
import logging
from functools import lru_cache

from langchain_community.utilities import SQLDatabase
from sqlalchemy import Engine, create_engine

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError

logger = logging.getLogger(__name__)


@lru_cache
def get_engine() -> Engine:
    """The app's only engine. It connects as the READ-ONLY database role."""
    if not settings.database_url:
        raise ServiceUnavailableError("DATABASE_URL is not set in backend/.env.")
    timeout_ms = settings.sql_timeout_seconds * 1000
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,  # test a pooled connection before using it
        # Extra protection on every connection, on top of the role's own settings:
        # read-only transactions and a hard statement timeout.
        connect_args={
            "options": f"-c default_transaction_read_only=on -c statement_timeout={timeout_ms}",
            "connect_timeout": 5,
        },
    )


@lru_cache
def get_sql_database() -> SQLDatabase:
    """LangChain's view of the database, restricted to the approved tables."""
    db = SQLDatabase(
        engine=get_engine(),
        include_tables=settings.allowed_tables,
        sample_rows_in_table_info=3,  # show the LLM 3 example rows per table
    )
    logger.info("LangChain SQLDatabase ready (dialect=%s, tables=%s)", db.dialect, db.get_usable_table_names())
    return db
