import os
from sqlalchemy import create_engine, text
from langchain_google_genai import ChatGoogleGenerativeAI
from app.agents.state import NL2SQLState

APP_DB_URL = os.getenv("APP_DATABASE_URL")
app_engine = create_engine(APP_DB_URL)

# Initialize Gemini
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, convert_system_message_to_human=True)

def knowledge_agent_node(state: NL2SQLState) -> dict:
    """
    Retrieves business definitions and aligns the user's intent.
    """
    print("--- [Agent] Knowledge & NLU ---")
    dataset = state["dataset_name"]
    question = state["user_question"]
    
    # 1. Fetch relevant business definitions for this dataset
    # In a production app, we would use vector search (embeddings) here. 
    # For now, we fetch definitions for the active dataset to give Gemini context.
    business_rules = ""
    try:
        with app_engine.connect() as conn:
            query = text("""
                SELECT table_name, column_name, definition_text 
                FROM business_definitions 
                WHERE table_name LIKE :dataset_prefix
            """)
            rules = conn.execute(query, {"dataset_prefix": f"{dataset}.%"}).fetchall()
            
            for rule in rules:
                business_rules += f"- In {rule[0]}.{rule[1]}: {rule[2]}\n"
    except Exception as e:
        print("Error fetching business rules:", e)

    # 2. (Optional) Ask Gemini to parse the intent before passing to SQL Agent
    # This helps break down complex questions like "deviation in percentage"
    # into a clear step-by-step SQL strategy.
    
    prompt = f"""
    You are an NLU expert. Analyze the user's question and the available business rules.
    Summarize the exact logic needed for the SQL query.
    
    User Question: {question}
    Business Rules:
    {business_rules}
    
    Output a concise strategy for the SQL writer.
    """
    
    strategy = llm.invoke(prompt).content
    
    combined_context = f"BUSINESS RULES:\n{business_rules}\n\nNLU STRATEGY:\n{strategy}"
    
    return {"business_context": combined_context}