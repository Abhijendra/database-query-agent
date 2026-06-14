from typing import TypedDict, Optional, Literal, List

class AgentState(TypedDict):
    question: str
    conversation_history: List[dict]
    intent: Optional[Literal["transactional_query", "off_topic"]]
    selected_tables: Optional[List[str]]
    sql_query: Optional[str]
    validation_error: Optional[str]
    db_status: Optional[Literal["success", "empty", "error"]]
    retry_count: int
    results: Optional[str]
    summary: Optional[str]
    final_answer: Optional[str]