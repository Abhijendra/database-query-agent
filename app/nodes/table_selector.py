# from langchain_core.messages import SystemMessage, HumanMessage

from app.state import AgentState
# from app.llm.client import get_llm

def select_tables(state: AgentState):
    # question = state["question"]
    # llm = get_llm()
#     result = llm.invoke([
#         SystemMessage(content="""

# """),
#         HumanMessage(content=question)
#     ])
    return {"selected_tables": ["Transactions"]}