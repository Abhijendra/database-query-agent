from pydantic import BaseModel
from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage
from app.state import AgentState
from app.llm.client import get_llm

class IntentClassifier(BaseModel):
    intent: Literal["transactional_query", "off_topic"]


def classify_intent(state:AgentState):
    question = state["question"]
    llm = get_llm(model="gpt-3.5-turbo")
    structured_llm = llm.with_structured_output(IntentClassifier)
    result = structured_llm.invoke([
        SystemMessage(content="""
                    You are a classifier agent for UPI based application. Your task is ONLY to classify the question into `transactional_query` or `off_topic` based on the nature of the question.

                    Rule of thumb: If a question cannot be answered by querying a database table, it is off-topic — **even if it mentions UPI**.

                    Classify these kind of questions as `off_topic`:
                    1. What is UPI?
                    2. What is the distance between India and the US?
                    3. What is the radius of the Earth?
                    4. Solve a DSA question.
                    5. Who is the president of the US?
                    6. Give me a recipe for overnight oats.
                    7. Give me an architecture diagram of UPI.

                    Classify these as `transactional_query`:

                    1. Give me the count of failure transactions in the last 1 hour.
                    2. Give me the count of success transactions in the last 15 minutes.
                    3. What was the time when the last successful transaction happened?
                    4. Give a summary of the last 50 transactions.
                    5. What is the average response time of transactions in the last 30 minutes?

"""),
        HumanMessage(content=question)
    ])
    return {"intent": result.intent}