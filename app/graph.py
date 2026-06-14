from langgraph.graph import StateGraph, START, END

from app.state import AgentState
from app.nodes.intent_classifier import classify_intent
from app.nodes.decline import decline
from app.nodes.table_selector import select_tables
from app.nodes.sql_builder import build_sql
from app.nodes.sql_validator import validate_sql
from app.nodes.db_query_provider import query_db
from app.nodes.db_status_provider import end_with_error
from app.nodes.result_summarizer import summarize_result

MAX_RETRIES = 10

def route_intent(state: AgentState) -> str:
    if state["intent"] == "transactional_query":
        return "select_tables"
    return "decline"

def route_validation(state: AgentState) -> str:
    if state["validation_error"] and state["retry_count"] < MAX_RETRIES:
        return "build_sql"
    if state["validation_error"]:
        return "end_with_error"
    return "query_db"

def route_results(state:AgentState) -> str:
    if state["db_status"] == "success":
        return "summarize_result"
    else:
        return "post_to_teams"

def build_graph():
    graph = StateGraph(AgentState)

    # Add nodes 
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("decline", decline)
    graph.add_node("select_tables", select_tables)
    graph.add_node("build_sql", build_sql)
    graph.add_node("validate_sql", validate_sql)
    graph.add_node("end_with_error", end_with_error)
    graph.add_node("query_db", query_db)
    graph.add_node("summarize_result", summarize_result)

    # Add edges
    graph.add_edge(START, "classify_intent")
    graph.add_conditional_edges("classify_intent", route_intent)
    graph.add_edge("decline", END)
    graph.add_edge("select_tables", "build_sql")
    graph.add_edge("build_sql", "validate_sql")
    graph.add_conditional_edges("validate_sql", route_validation)
    graph.add_conditional_edges("query_db", route_results)

    return graph.compile()