from langgraph.graph import StateGraph, END
from app.agents.state import NL2SQLState
from app.agents.schema_agent import schema_agent_node
from app.agents.knowledge_agent import knowledge_agent_node
from app.agents.sql_agent import sql_agent_node
from app.agents.execute_agent import execution_node

# 1. Define the routing logic (The Loop)
def route_execution(state: NL2SQLState):
    """
    Determines whether to finish or loop back based on SQL execution success.
    """
    error = state.get("sql_error", "")
    iteration = state.get("iteration_count", 0)
    
    if error and iteration < 3: # Max 3 retries to prevent infinite loops
        return "rewrite_sql"
    elif error:
        return "end_with_error"
    else:
        return "success"

# 2. Build the Graph
workflow = StateGraph(NL2SQLState)

# Add Nodes
workflow.add_node("SchemaAgent", schema_agent_node)
workflow.add_node("NLUAgent", knowledge_agent_node)
workflow.add_node("SQLAgent", sql_agent_node)
workflow.add_node("ExecuteAgent", execution_node)

# Add Edges (The Flow)
workflow.set_entry_point("SchemaAgent")
workflow.add_edge("SchemaAgent", "NLUAgent")
workflow.add_edge("NLUAgent", "SQLAgent")
workflow.add_edge("SQLAgent", "ExecuteAgent")

# Conditional Edge for Self-Correction
workflow.add_conditional_edges(
    "ExecuteAgent",
    route_execution,
    {
        "rewrite_sql": "SQLAgent",  # Loop back!
        "end_with_error": END,      # Give up after 3 tries
        "success": END              # Finish successfully
    }
)

# Compile the final application
nl2sql_app = workflow.compile()