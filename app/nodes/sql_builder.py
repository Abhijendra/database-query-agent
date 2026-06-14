from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from app.state import AgentState
from app.llm.client import get_llm

SCHEMA = """
Table: Transactions
Columns:
txn_id       TEXT PRIMARY KEY
payer_vpa    TEXT    -- use this, NOT payer_handle
payee_vpa    TEXT    -- use this, NOT payee_handle
timestamp    DATETIME -- use this for time filters, NOT txn_date / txn_time
status       TEXT    -- values: 'SUCCESS', 'FAILURE', 'PENDING'. Use this, NOT is_successful
amount       REAL    -- use this, NOT amount_paise
rrn          TEXT
response_code TEXT
failure_reason TEXT
txn_type     TEXT
app_name     TEXT
created_at   DATETIME
updated_at   DATETIME
"""

SYSTEM_PROMPT = """
    You are an SQL expert. Generate a single, read-only SQLite SELECT query to answer the user's question. 
 Rules:
  - Only use the tables and columns listed in the schema below.
  - Only generate SELECT statements. Never use INSERT, UPDATE, DELETE, or DROP.
  - For time-window filters (e.g. "last 1 hour"), use: timestamp >= datetime('now', '-1 hour')
  - Return ONLY the raw SQL query — no markdown, no explanation, no backticks.
 Schema:
   {schema}
"""

def build_sql(state: AgentState):
    question = state["question"]
    history = state["conversation_history"]
    # selected_tables = state["selected_tables"]

    llm = get_llm()
    messages = [SystemMessage(content=SYSTEM_PROMPT.format(schema=SCHEMA))]
    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=question))

    result = llm.invoke(messages)
    sql_query = result.content.strip()
    return {"sql_query": sql_query}
    