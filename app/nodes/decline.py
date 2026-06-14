from app.state import AgentState

def decline(state:AgentState):
    return {"summary": "Please ask a UPI incident related question. I can only answer questions about UPI transactions. Please ask something related to transaction data."}
