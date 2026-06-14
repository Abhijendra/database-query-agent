import re
import sqlite3
import logging

from app.state import AgentState

logger = logging.getLogger(__name__)

VALID_COLUMNS = {
    "txn_id", "payer_vpa", "payee_vpa", "timestamp", "status", "amount",
    "rrn", "response_code", "failure_reason", "txn_type", "app_name",
    "created_at", "updated_at",
}

# Used by _check_grammar to give sqlite3 a real schema to validate against
_CREATE_TRANSACTIONS = """
CREATE TABLE Transactions (
    txn_id        TEXT PRIMARY KEY,
    payer_vpa     TEXT,
    payee_vpa     TEXT,
    timestamp     DATETIME,
    status        TEXT CHECK(status IN ('SUCCESS', 'FAILURE', 'PENDING')),
    amount        REAL,
    rrn           TEXT,
    response_code TEXT,
    failure_reason TEXT,
    txn_type      TEXT,
    app_name      TEXT,
    created_at    DATETIME,
    updated_at    DATETIME
)
"""

_SQL_KEYWORDS = {
    "select", "from", "where", "and", "or", "not", "in", "is", "null",
    "order", "by", "group", "having", "limit", "offset", "distinct",
    "count", "sum", "avg", "min", "max", "as", "asc", "desc", "between",
    "like", "case", "when", "then", "else", "end", "join", "on", "inner",
    "left", "right", "outer", "cross", "union", "all", "exists",
    "datetime", "strftime", "julianday", "date", "time", "now",
    "transactions",
}

_FORBIDDEN_KEYWORDS = {"insert", "update", "delete", "drop", "alter", "create", "truncate"}


def _check_select_only(sql: str) -> str | None:
    """Reject anything that isn't a SELECT statement."""
    first_token = sql.strip().split()[0].lower()
    if first_token != "select":
        return f"Only SELECT queries are allowed. Got: {first_token!r}"

    for keyword in _FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", sql, re.IGNORECASE):
            return f"Forbidden keyword {keyword!r} in query."

    return None


def _check_columns(sql: str) -> str | None:
    """Reject queries that reference columns not in the Transactions schema."""
    # Strip string literals so column names inside quoted values are ignored
    stripped = re.sub(r"'[^']*'", "''", sql)

    tokens = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', stripped)
    unknown = {
        t for t in tokens
        if t.lower() not in _SQL_KEYWORDS and t.lower() not in VALID_COLUMNS
    }
    if unknown:
        return f"Unknown column(s) referenced: {', '.join(sorted(unknown))}"

    return None


def _check_grammar(sql: str) -> str | None:
    """Reject queries with SQLite syntax errors using an in-memory DB."""
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(_CREATE_TRANSACTIONS)
        conn.execute(f"EXPLAIN {sql}")
        return None
    except sqlite3.Error as e:
        return f"SQL syntax error: {e}"
    finally:
        conn.close()


def validate_sql(state: AgentState) -> dict:
    sql = state["sql_query"]
    retry_count = state.get("retry_count", 0)

    logger.info("Validating SQL (attempt %d): %s", retry_count + 1, sql)

    error = (
        _check_select_only(sql)
        or _check_columns(sql)
        or _check_grammar(sql)
    )

    if error:
        logger.warning("Validation failed: %s", error)
    else:
        logger.info("SQL passed validation.")

    return {
        "validation_error": error,
        "retry_count": retry_count + 1,
    }
