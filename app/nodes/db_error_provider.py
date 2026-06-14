from app.state import AgentState

def end_with_error(state:AgentState):
    final_answer = "Results not fetched from DB, please refine your question."
    return {"summary": final_answer, "final_answer": final_answer}