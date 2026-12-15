"""
The tools the agent is allowed to call.

LangChain concept: Tools
    A tool is a Python function plus a name and description. The LLM reads the
    descriptions and decides which tool to call and with what arguments
    ("tool calling"); LangChain runs the function and sends the output back.

LangChain concept: SQLDatabaseToolkit
    A ready-made set of SQL tools built on SQLDatabase. We REUSE its two
    read-only tools (list tables, show schema) but REPLACE its query tool: the
    toolkit's `sql_db_query` runs SQL without our validator, so we provide our
    own `run_sql_query` that goes through sql_service.run_query().
"""
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool, tool

from app.core.exceptions import AppError
from app.langchain.database import get_sql_database
from app.services import sql_service

# Rows shown to the LLM. It only needs enough to write the answer; the full
# result is re-run and sent to the frontend separately.
MAX_ROWS_FOR_LLM = 25
SAFE_TOOLKIT_TOOLS = {"sql_db_list_tables", "sql_db_schema"}


@tool
def run_sql_query(query: str) -> str:
    """Run ONE read-only PostgreSQL SELECT query and return the result rows.

    Input must be a single valid SELECT statement using only the allowed tables.
    If the query is invalid, an error message is returned: fix the query and retry.
    """
    try:
        result = sql_service.run_query(query)
    except AppError as e:
        # Return the error as text (instead of raising) so the agent can read it and retry.
        return f"Error: {e.message}"

    lines = [" | ".join(result.columns)]
    lines += [" | ".join(str(v) for v in row) for row in result.rows[:MAX_ROWS_FOR_LLM]]
    summary = f"{result.row_count} row(s) returned"
    if result.row_count > MAX_ROWS_FOR_LLM:
        summary += f" (only the first {MAX_ROWS_FOR_LLM} shown here)"
    if result.truncated:
        summary += "; results were capped by the row limit"
    return "\n".join(lines) + f"\n\n{summary}.\nSQL executed:\n{result.sql}"


def build_sql_tools(llm: BaseChatModel) -> list[BaseTool]:
    toolkit = SQLDatabaseToolkit(db=get_sql_database(), llm=llm)
    safe_tools = [t for t in toolkit.get_tools() if t.name in SAFE_TOOLKIT_TOOLS]
    return [*safe_tools, run_sql_query]
