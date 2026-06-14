from langchain_core.messages import SystemMessage
from app.llm.client import get_llm

SYSTEM_PROMPT = """
You are a summarizer agent. You will receive an input of list of converation messages between user and assistant. Your task is to summarise the conversation. Produce a compact factual summary of the conversation so far (no invented details).
Rules:
1. Only use numbers and facts present in the data. 
2. Do not invent or infer values.

Conversation: {history}
"""

class MemoryManager:

    def __init__(self):
        pass

    def append_turn(self, history, question, answer):
        history.append({"role":"user", "content": question})
        history.append({"role":"assistant", "content": answer})
        return history

    def maybe_summarize(self, history, threshold=10):
        if len(history) <= threshold:
            return history
        llm = get_llm()
        result = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT.format(history=history)),
        ])
        summary_message = {"role":"assistant", "content":result.content}
        recent_messages = history[-4:]
        return [summary_message] + recent_messages