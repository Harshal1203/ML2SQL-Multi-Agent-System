from typing import TypedDict, Annotated, List, Dict, Any
import operator

class NL2SQLState(TypedDict):
    """
    The shared state that travels between agents in the LangGraph workflow.
    """
    # Inputs from the user
    user_question: str
    dataset_name: str          # e.g., "superhero" (determines the active schema)
    session_id: str            # For fetching chat history
    
    # Context gathered by agents
    chat_history: List[str]
    schema_info: str           # The DDL/Table structures mapped by the Schema Agent
    business_context: str      # The "commonsense evidence" found by the NLU Agent
    
    # SQL Generation & Execution
    generated_sql: str
    execution_result: List[Dict[str, Any]]
    sql_error: str
    iteration_count: int       # To prevent infinite loops if SQL keeps failing
    
    # Final Output
    final_answer: str