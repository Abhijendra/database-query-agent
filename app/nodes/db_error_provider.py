from app.state import AgentState

def end_with_error(state:AgentState):
    return "Error occured while building SQL. Please refine your question."