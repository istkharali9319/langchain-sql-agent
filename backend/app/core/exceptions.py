"""
Custom exceptions.

Services raise these with a friendly message and an HTTP status code. The
handler in main.py turns them into JSON responses, so services never need to
know about FastAPI.
"""


class AppError(Exception):
    """Base error for expected, user-facing failures."""

    status_code: int = 400

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class NotFoundError(AppError):
    status_code = 404


class ServiceUnavailableError(AppError):
    """A dependency (database, OpenAI) is not configured or not reachable."""

    status_code = 503


class SQLValidationError(AppError):
    """The SQL failed our safety checks (not read-only, unknown table, ...)."""

    status_code = 400


class SQLExecutionError(AppError):
    """PostgreSQL rejected or cancelled the query (syntax error, timeout, ...)."""

    status_code = 400
