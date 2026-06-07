import os
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import List, Optional

# Import the LangGraph workflow and DB models we built earlier
from app.agents.graph import nl2sql_app
from app.database.models import ChatHistory, ApprovedQuery, Base

# --- Database Setup for the App DB ---
APP_DB_URL = os.getenv("APP_DATABASE_URL")
engine = create_engine(APP_DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pydantic Schemas for Request Validation ---
class ChatRequest(BaseModel):
    session_id: str
    dataset: str         # e.g., "superhero"
    question: str

class FeedbackRequest(BaseModel):
    natural_language_question: str
    sql_query: str       # This might be modified by the human expert
    is_approved: bool    # True if the human approves it to be saved

# --- 1. The Main Chat & Generation Endpoint ---
@router.post("/chat")
async def process_chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Takes the user's natural language question, fetches history, runs the multi-agent graph,
    and saves the interaction.
    """
    try:
        # 1. Fetch Chat History for Context
        # We grab the last 5 interactions to keep context without blowing up the token window
        past_chats = db.query(ChatHistory).filter(
            ChatHistory.session_id == request.session_id
        ).order_by(ChatHistory.created_at.asc()).limit(10).all()
        
        history_strings = [f"{chat.role}: {chat.message}" for chat in past_chats]

        # 2. Setup the Initial State for LangGraph
        initial_state = {
            "user_question": request.question,
            "dataset_name": request.dataset,
            "session_id": request.session_id,
            "chat_history": history_strings,
            "iteration_count": 0
        }
        
        # 3. Invoke the Multi-Agent Brain
        final_state = nl2sql_app.invoke(initial_state)
        
        generated_sql = final_state.get("generated_sql", "")
        error = final_state.get("sql_error", "")
        data = final_state.get("execution_result", [])
        
        # 4. Save to Chat History Database
        # Save User Question
        user_msg = ChatHistory(session_id=request.session_id, role="user", message=request.question)
        db.add(user_msg)
        
        # Save Agent Response (Store the SQL if successful, or the error if it failed)
        agent_msg = ChatHistory(
            session_id=request.session_id, 
            role="assistant", 
            message=f"Generated SQL:\n{generated_sql}" if not error else f"Failed to generate SQL. Error: {error}"
        )
        db.add(agent_msg)
        db.commit()

        # 5. Return payload to Frontend UI
        return {
            "status": "success" if not error else "error",
            "generated_sql": generated_sql,
            "data": data,
            "error": error
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# --- 2. Human-in-the-loop / Knowledge Base Endpoint ---
@router.post("/feedback")
async def save_approved_query(request: FeedbackRequest, db: Session = Depends(get_db)):
    """
    Allows human experts to review generated SQL, edit it if necessary, 
    and save it to the database for future reference by the Knowledge Agent.
    """
    try:
        new_approved = ApprovedQuery(
            natural_language_question=request.natural_language_question,
            sql_query=request.sql_query,
            is_approved=request.is_approved
        )
        db.add(new_approved)
        db.commit()
        
        return {"status": "success", "message": "Query saved to Knowledge Base successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# --- 3. Fetch History Endpoint ---
@router.get("/history/{session_id}")
async def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    """
    Fetches the history for a specific session so the UI can reconstruct the chat.
    """
    try:
        chats = db.query(ChatHistory).filter(
            ChatHistory.session_id == session_id
        ).order_by(ChatHistory.created_at.asc()).all()
        
        return {"session_id": session_id, "history": chats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))