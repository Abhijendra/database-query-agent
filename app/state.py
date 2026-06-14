from typing import TypedDict, Optional, Literal

class AgentState(TypedDict):
    question: str 
    intent: Optional[Literal["transactional_query", "off_topic"]]
    sql_query: Optional[str]
    results: Optional[str]
    summary: Optional[str]
