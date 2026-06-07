from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from app.agents.state import NL2SQLState

# Using Gemini 1.5 Pro for complex coding tasks
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, convert_system_message_to_human=True)

def sql_agent_node(state: NL2SQLState) -> dict:
    """
    Generates a PostgreSQL query based on the schema, business logic, and user question.
    """
    print(f"--- [Agent] SQL Generation (Iteration: {state.get('iteration_count', 0)}) ---")
    
    question = state["user_question"]
    schema = state["schema_info"]
    context = state["business_context"]
    error = state.get("sql_error", "")
    previous_sql = state.get("generated_sql", "")

    # Base prompt instructions
    system_message = f"""
    You are an expert PostgreSQL developer. Your goal is to write a syntactically correct PostgreSQL query to answer the user's question.
    
    Here is the Database Schema:
    {schema}
    
    Here are the specific Business Rules & Definitions you MUST follow:
    {context}
    """

    # If we are looping back due to an error, we add the error context
    if error:
        system_message += f"""
        \nWARNING: Your previous SQL attempt failed!
        Previous SQL: {previous_sql}
        Error Message: {error}
        
        Fix the error and output a corrected PostgreSQL query.
        """

    system_message += "\nReturn ONLY the raw SQL query. Do not wrap it in markdown blockquotes (```sql). No explanations."

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        ("human", "{question}")
    ])

    chain = prompt | llm
    result = chain.invoke({"question": question})
    
    # Clean up the output in case Gemini adds markdown anyway
    clean_sql = result.content.replace("```sql", "").replace("```", "").strip()
    
    return {"generated_sql": clean_sql}