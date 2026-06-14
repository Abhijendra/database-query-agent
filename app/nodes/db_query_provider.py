import json
import logging
import sqlite3
from pathlib import Path

from app.state import AgentState

logger = logging.getLogger(__name__)

DB_PATH = Path("data/upi.db")

def query_db(state: AgentState):
    sql_query = state["sql_query"]
    logger.info("Executing SQL: %s", sql_query)
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(sql_query)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"DB error: {e}", exc_info=True)
        return {
            "db_status": "error",
            "results": "results not fetched from DB, please refine your question."
        }
    
    if not rows:
        logger.info("Query returned no rows.")
        return {
            "db_status": "empty",
            "results": "No rows fetched from DB."
        }
    
    logger.info(f"Query returned {len(rows)}row(s).")
    return {
            "db_status": "success",
            "results": json.dumps(rows),
    }