import os
from sqlalchemy import create_engine, text
from app.agents.state import NL2SQLState

TARGET_DB_URL = os.getenv("TARGET_DATABASE_URL")
engine = create_engine(TARGET_DB_URL)

def schema_agent_node(state: NL2SQLState) -> dict:
    """
    Retrieves the table schema for the requested dataset.
    """
    print("--- [Agent] Schema Intelligence ---")
    dataset = state["dataset_name"]
    
    schema_details = []
    
    try:
        with engine.connect() as conn:
            # 1. Switch to the correct dataset schema
            conn.execute(text(f"SET search_path TO {dataset};"))
            
            # 2. Get all tables in this schema
            tables_query = text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = :schema
            """)
            tables = conn.execute(tables_query, {"schema": dataset}).fetchall()
            
            # 3. Get columns for each table
            for table in tables:
                table_name = table[0]
                cols_query = text("""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_schema = :schema AND table_name = :table
                """)
                columns = conn.execute(cols_query, {"schema": dataset, "table": table_name}).fetchall()
                
                col_strs = [f"{col[0]} ({col[1]})" for col in columns]
                schema_details.append(f"Table: {table_name} | Columns: {', '.join(col_strs)}")
                
        return {"schema_info": "\n".join(schema_details)}
        
    except Exception as e:
        return {"sql_error": f"Failed to fetch schema: {str(e)}"}