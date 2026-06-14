from langgraph.graph import StateGraph, START, END

from app.state import AgentState
from app.nodes.intent_classifier import classify_intent
from app.nodes.decline import decline
from app.nodes.table_selector import select_tables
from app.nodes.sql_builder import build_sql
from app.nodes.sql_validator import validate_sql


def route_intent(state: AgentState) -> str:
    if state["intent"] == "transactional_query":
        return "select_tables"
    return "decline"


def build_graph():
    graph = StateGraph(AgentState)

    # Add nodes 
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("decline", decline)
    graph.add_node("select_tables", select_tables)
    graph.add_node("build_sql", build_sql)
    graph.add_node("validate_sql", validate_sql)

    # Add edges
    graph.add_edge(START, "classify_intent")
    graph.add_conditional_edges("classify_intent", route_intent)
    graph.add_edge("decline", END)
    graph.add_edge("select_tables", "build_sql")
    graph.add_edge("build_sql", "validate_sql")

    return graph.compile()