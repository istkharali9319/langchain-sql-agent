"""
Safe SQL execution and schema inspection.

run_query() is the ONLY place in the app that executes SQL. Every query goes:
    validate (sql_validator) -> read-only transaction -> fetch at most N rows
    -> convert values to JSON-friendly types.
"""
import datetime as dt
import logging
import time
import uuid
from dataclasses import dataclass, field
from decimal import Decimal

from sqlalchemy import inspect, text
from sqlalchemy.exc import DBAPIError, OperationalError

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableError, SQLExecutionError
from app.langchain.database import get_engine
from app.utils.sql_validator import validate_sql

logger = logging.getLogger(__name__)


@dataclass
class QueryResult:
    sql: str
    columns: list[str] = field(default_factory=list)
    rows: list[list] = field(default_factory=list)
    row_count: int = 0
    truncated: bool = False


def _to_json_value(value):
    """PostgreSQL types -> values FastAPI can send as JSON."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, (dt.date, dt.datetime, dt.time)):
        return value.isoformat()
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [_to_json_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _to_json_value(v) for k, v in value.items()}
    return str(value)


def _db_error_message(error: DBAPIError) -> str:
    original = str(getattr(error, "orig", error)).strip().splitlines()[0]
    if "statement timeout" in original or "canceling statement" in original:
        return f"The query took longer than {settings.sql_timeout_seconds}s and was cancelled."
    return f"The database rejected the query: {original}"


def run_query(sql: str) -> QueryResult:
    """Validate and execute one read-only query. Raises SQLValidationError / SQLExecutionError."""
    validated = validate_sql(sql, settings.allowed_tables, settings.sql_max_rows)
    started = time.perf_counter()
    try:
        with get_engine().connect() as conn:
            with conn.begin():  # explicit transaction, rolled back/closed afterwards
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
                # exec_driver_sql sends the SQL straight to psycopg (text() would treat
                # ":word" as a bind parameter). psycopg reads "%" as a placeholder, so
                # a LIKE 'A%' must be sent as 'A%%'.
                result = conn.exec_driver_sql(validated.sql.replace("%", "%%"))
                columns = list(result.keys())
                raw_rows = result.fetchmany(settings.sql_max_rows)
    except OperationalError as e:
        if "timeout" in str(e.orig).lower() or "canceling statement" in str(e.orig):
            raise SQLExecutionError(_db_error_message(e))
        logger.error("Database connection failed: %s", e.orig)
        raise ServiceUnavailableError("Cannot connect to the database. Is PostgreSQL running?")
    except DBAPIError as e:
        raise SQLExecutionError(_db_error_message(e))

    rows = [[_to_json_value(v) for v in row] for row in raw_rows]
    elapsed_ms = (time.perf_counter() - started) * 1000
    logger.info("SQL ok: %d rows in %.0f ms", len(rows), elapsed_ms)
    return QueryResult(
        sql=validated.sql,
        columns=columns,
        rows=rows,
        row_count=len(rows),
        # We capped it and hit the cap: there are probably more rows.
        truncated=validated.limit_added and len(rows) >= settings.sql_max_rows,
    )


def check_connection() -> bool:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:  # noqa: BLE001 - health check: any failure means "not connected"
        return False


def list_tables() -> list[str]:
    """Approved tables that actually exist in the database."""
    try:
        existing = set(inspect(get_engine()).get_table_names(schema="public"))
    except OperationalError:
        raise ServiceUnavailableError("Cannot connect to the database. Is PostgreSQL running?")
    return [t for t in settings.allowed_tables if t in existing]


def get_schema() -> list[dict]:
    """Columns of every approved table, for the frontend's schema viewer."""
    inspector = inspect(get_engine())
    tables = []
    for table in list_tables():
        pk = set(inspector.get_pk_constraint(table, schema="public").get("constrained_columns", []))
        columns = [
            {
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col["nullable"],
                "primary_key": col["name"] in pk,
            }
            for col in inspector.get_columns(table, schema="public")
        ]
        tables.append({"name": table, "columns": columns})
    return tables
