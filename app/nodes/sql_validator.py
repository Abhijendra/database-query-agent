from app.state import AgentState

def _check_other_than_select(sql_query:str):
    return False

def _check_bad_grammer(sql_query:str):
    return False

def _check_columns_correctness(sql_query:str):
    return False


def _validate(sql_query:str):
    return _check_other_than_select(sql_query) or \
            _check_columns_correctness(sql_query) or \
            _check_bad_grammer(sql_query)    

def validate_sql(state:AgentState):
    sql_query = state["sql_query"]
    return _validate(sql_query)
