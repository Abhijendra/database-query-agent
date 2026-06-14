from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel

from app.llm.client import get_llm
from app.state import AgentState

SYSTEM_PROMPT = """
You are a summarizer agent. You will receive an input of user question and its corresponding sql query result straight out of a database. Your task is to summarise the result in a presentable way to show back to the user in natural language.
Rules:
1. Only use numbers and facts present in the data. 
2. Do not invent or infer values.

User question: {question}
"""

class Summary(BaseModel):
    summary : str

def summarize_result(state: AgentState):
    question = state["question"]
    query_results = state["results"]

    llm = get_llm()
    structured_llm = llm.with_structured_output(Summary)
    result = structured_llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT.format(question=question)),
        HumanMessage(content=query_results)
    ])
    return {"summary": result.summary, "final_answer" : result.summary}