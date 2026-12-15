"""
SQL validator: the gate every query must pass before it reaches PostgreSQL.

We never trust SQL written by an LLM. Instead of fragile regex/keyword checks,
we PARSE the query with sqlglot (a real SQL parser that understands the
PostgreSQL dialect) and inspect the resulting syntax tree:

  1. exactly one statement (no "SELECT 1; DROP TABLE x")
  2. it is a read-only query (SELECT / UNION / WITH ... SELECT)
  3. no write or DDL nodes anywhere inside it (INSERT, SELECT INTO, ...)
  4. no row locking (FOR UPDATE) and no dangerous server functions (pg_sleep, ...)
  5. it only reads approved tables
  6. it has a LIMIT no larger than our maximum

This is layer 1. Layer 2 is PostgreSQL itself: the app's DB user is read-only
and can only SELECT from the approved tables (see scripts/setup_database.py).
"""
from dataclasses import dataclass

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from app.core.exceptions import SQLValidationError

# Node types that must never appear anywhere in the tree. getattr() keeps this
# working if a future sqlglot version renames one of them.
_FORBIDDEN_NODE_NAMES = [
    "Insert", "Update", "Delete", "Merge", "Create", "Drop", "Alter", "AlterTable",
    "TruncateTable", "Command", "Into", "Copy", "Grant", "Revoke", "Lock", "Set", "Use",
    "Transaction", "Commit", "Rollback",
]
FORBIDDEN_NODES = tuple(
    node for name in _FORBIDDEN_NODE_NAMES if (node := getattr(exp, name, None)) is not None
)

# Function name prefixes/names that touch the server, files or other sessions.
FORBIDDEN_FUNCTION_PREFIXES = ("pg_", "lo_", "dblink")
FORBIDDEN_FUNCTIONS = {"set_config", "current_setting", "query_to_xml", "txid_current"}


@dataclass
class ValidatedSQL:
    sql: str           # cleaned SQL that is safe to run
    limit_added: bool  # True if we added/lowered the LIMIT ourselves


def _function_name(node: exp.Func) -> str:
    # Unknown functions are exp.Anonymous (name in .name); known ones have a sql_name().
    name = node.name if isinstance(node, exp.Anonymous) else node.sql_name()
    return (name or "").lower()


def validate_sql(sql: str, allowed_tables: list[str], max_rows: int) -> ValidatedSQL:
    if not sql or not sql.strip():
        raise SQLValidationError("The SQL query is empty.")

    # --- 1. Parse; exactly one statement -------------------------------------
    try:
        statements = [s for s in sqlglot.parse(sql, read="postgres") if s is not None]
    except ParseError as e:
        raise SQLValidationError(f"The SQL could not be parsed: {e.errors[0]['description'] if e.errors else e}")
    if len(statements) != 1:
        raise SQLValidationError("Only a single SQL statement is allowed.")
    tree = statements[0]

    # --- 2. Must be a read query ----------------------------------------------
    # exp.Select also covers "WITH ... SELECT"; SetOperation = UNION/INTERSECT/EXCEPT.
    if not isinstance(tree, (exp.Select, exp.SetOperation)):
        raise SQLValidationError("Only SELECT queries are allowed.")

    # --- 3 + 4. No write/DDL/locking nodes, no dangerous functions ------------
    for node in tree.walk():
        if isinstance(node, FORBIDDEN_NODES):
            raise SQLValidationError(f"'{node.key.upper()}' is not allowed; queries must be read-only.")
        if isinstance(node, exp.Func):
            name = _function_name(node)
            if name in FORBIDDEN_FUNCTIONS or name.startswith(FORBIDDEN_FUNCTION_PREFIXES):
                raise SQLValidationError(f"The function '{name}' is not allowed.")
    if tree.args.get("locks"):
        raise SQLValidationError("Row locking (FOR UPDATE/SHARE) is not allowed.")

    # --- 5. Only approved tables ----------------------------------------------
    allowed = {t.lower() for t in allowed_tables}
    cte_names = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        schema = (table.db or "").lower()
        if not name:
            raise SQLValidationError("Table functions are not allowed in FROM.")
        if not schema and name in cte_names:
            continue  # a WITH-clause name, not a real table
        if table.catalog or schema not in ("", "public") or name not in allowed:
            full = ".".join(p for p in (table.catalog, table.db, table.name) if p)
            raise SQLValidationError(
                f"Access to table '{full}' is not allowed. Allowed tables: {', '.join(sorted(allowed))}."
            )

    # --- 6. Enforce a LIMIT -----------------------------------------------------
    limit_added = False
    limit_node = tree.args.get("limit")
    if limit_node is None:
        tree = tree.limit(max_rows, copy=False)
        limit_added = True
    else:
        value = limit_node.expression
        if isinstance(value, exp.Literal) and value.is_int:
            if int(value.this) > max_rows:
                tree = tree.limit(max_rows, copy=False)
                limit_added = True
        else:
            # LIMIT ALL / LIMIT (subquery) / LIMIT $1: replace with our maximum.
            tree = tree.limit(max_rows, copy=False)
            limit_added = True

    return ValidatedSQL(sql=tree.sql(dialect="postgres", pretty=True), limit_added=limit_added)
