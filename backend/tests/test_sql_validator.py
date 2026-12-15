import pytest

from app.core.exceptions import SQLValidationError
from app.utils.sql_validator import validate_sql

ALLOWED = ["departments", "employees"]


def check(sql: str, max_rows: int = 100):
    return validate_sql(sql, ALLOWED, max_rows)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM employees",
        "SELECT d.name, count(*) FROM employees e JOIN departments d ON d.id = e.department_id GROUP BY d.name",
        "WITH top AS (SELECT * FROM employees ORDER BY salary DESC LIMIT 3) SELECT first_name FROM top",
        "SELECT name FROM departments UNION SELECT first_name FROM employees",
        "SELECT * FROM public.employees WHERE first_name LIKE 'A%' AND hire_date > '2020-01-01'::date",
    ],
)
def test_safe_queries_pass(sql):
    assert "LIMIT" in check(sql).sql


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "DELETE FROM employees",
        "UPDATE employees SET salary = 1",
        "DROP TABLE employees",
        "SELECT 1; DROP TABLE employees",
        "SELECT * INTO hack FROM employees",
        "WITH x AS (DELETE FROM employees RETURNING *) SELECT * FROM x",
        "SELECT * FROM employees FOR UPDATE",
        "SELECT * FROM users",
        "SELECT * FROM pg_catalog.pg_authid",
        "SELECT * FROM information_schema.tables",
        "SELECT * FROM generate_series(1, 10)",
        "SELECT pg_sleep(10)",
        "SELECT set_config('statement_timeout', '0', false)",
        "COPY employees TO '/tmp/x'",
    ],
)
def test_unsafe_queries_are_rejected(sql):
    with pytest.raises(SQLValidationError):
        check(sql)


def test_missing_limit_is_added():
    result = check("SELECT * FROM employees", max_rows=50)
    assert result.sql.rstrip().endswith("LIMIT 50")
    assert result.limit_added


def test_small_limit_is_kept():
    result = check("SELECT * FROM employees LIMIT 5", max_rows=50)
    assert result.sql.rstrip().endswith("LIMIT 5")
    assert not result.limit_added


def test_large_limit_is_capped():
    result = check("SELECT * FROM employees LIMIT 5000", max_rows=50)
    assert result.sql.rstrip().endswith("LIMIT 50")
