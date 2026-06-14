from fastapi import FastAPI
from pydantic import BaseModel

from app.memory import MemoryManager
from app.graph import build_graph

app = FastAPI()

memoryManager = MemoryManager()
sessions: dict[str, list] = {}

class AskRequest(BaseModel):
    session_id: str
    question: str

@app.post("/ask")
def ask(request:AskRequest): 
    
    session_id = request.session_id
    question = request.question

    history = sessions.get(session_id, [])

    initial_state = {
        "question": question,
        "conversation_history": history,
        "retry_count": 0
    }
    
    graph = build_graph()
    final_state = graph.invoke(initial_state)

    answer = final_state["final_answer"]
    memoryManager.append_turn(history, question, answer)
    history = memoryManager.maybe_summarize(history)

    sessions[session_id] = history

    return {"answer": answer}
