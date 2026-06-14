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
        final_answer = "results not fetched from DB, please refine your question."
        return {
            "db_status": "error",
            "results": final_answer,
            "final_answer": final_answer
        }
    
    if not rows:
        logger.info("Query returned no rows.")
        final_answer = "No rows fetched from DB."
        return {
            "db_status": "empty",
            "results": final_answer,
            "final_answer": final_answer
        }
    
    logger.info(f"Query returned {len(rows)}row(s).")
    final_answer = json.dumps(rows)
    return {
            "db_status": "success",
            "results": final_answer,
            "final_answer": final_answer
    }