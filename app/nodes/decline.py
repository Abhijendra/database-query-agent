from app.state import AgentState

def decline(state:AgentState):
    final_answer = "I can only answer questions about UPI transactions. Please ask something related to transaction data."
    return {
        "summary": final_answer,
        "final_answer": final_answer
        }
