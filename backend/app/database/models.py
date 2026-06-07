from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class BusinessDefinition(Base):
    """
    Stores metrics, concepts, entities, and CSV value_descriptions.
    """
    __tablename__ = "business_definitions"

    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String, index=True)
    column_name = Column(String, index=True)
    definition_text = Column(Text, nullable=False) # e.g., extracted value_description
    sql_equivalent = Column(Text, nullable=True)   # Optional SQL mapping
    created_at = Column(DateTime, default=datetime.utcnow)

class ApprovedQuery(Base):
    """
    Stores human-approved queries for the Knowledge Agent to reuse.
    """
    __tablename__ = "approved_queries"

    id = Column(Integer, primary_key=True, index=True)
    natural_language_question = Column(Text, nullable=False)
    sql_query = Column(Text, nullable=False)
    is_approved = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ChatHistory(Base):
    """
    Stores the conversation context for follow-up questions.
    """
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    role = Column(String) # 'user', 'agent_schema', 'agent_sql', etc.
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)