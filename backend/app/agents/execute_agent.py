import os
from sqlalchemy import create_engine, text
from app.agents.state import NL2SQLState

TARGET_DB_URL = os.getenv("TARGET_DATABASE_URL")
engine = create_engine(TARGET_DB_URL)

def execution_node(state: NL2SQLState) -> dict:
    """
    Executes the generated SQL. If it fails, it records the error for the SQL Agent to fix.
    """
    print("--- [Agent] Execution & Validation ---")
    dataset = state["dataset_name"]
    sql = state["generated_sql"]
    iteration = state.get("iteration_count", 0)
    
    try:
        with engine.connect() as conn:
            # Set search path to the current dataset schema
            conn.execute(text(f"SET search_path TO {dataset};"))
            
            # Execute the generated SQL (Wrap in a transaction and rollback if you want it to be strictly read-only)
            result = conn.execute(text(sql))
            rows = result.fetchall()
            
            # Convert row objects to dictionaries for JSON serialization
            column_names = result.keys()
            data = [dict(zip(column_names, row)) for row in rows]
            
            # Execution successful! Clear any previous errors.
            return {
                "execution_result": data, 
                "sql_error": "",
                "final_answer": "Query executed successfully."
            }
            
    except Exception as e:
        error_msg = str(e)
        print(f"SQL Error Caught: {error_msg}")
        return {
            "sql_error": error_msg,
            "iteration_count": iteration + 1
        }