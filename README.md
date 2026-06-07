# 🤖 NL2SQL Multi-Agent System

An intelligent, multi-agent AI system that translates natural language questions into accurate, executable PostgreSQL queries. Built for the JashDS Hackathon, this system features context-aware conversation memory, dynamic dataset switching, and a human-in-the-loop workflow.

## ✨ Features

- **Multi-Agent Orchestration:** Powered by LangGraph, utilizing four specialized agents (Schema, NLU/Knowledge, SQL Generation, and Execution/Validation) to draft, test, and self-correct SQL queries.
- **Dynamic Dataset Switching:** Seamlessly switch between different database schemas (e.g., Superhero, Toxicology) without changing a single line of backend code.
- **Human-in-the-Loop (HITL):** Allows human experts to review, edit, and approve generated SQL queries. Approved queries are stored in the system's Knowledge Base to improve future accuracy.
- **Conversation Memory:** Maintains chat history across sessions, allowing users to ask complex follow-up questions within the same context.
- **Modern UI/UX:** A responsive, chat-based interface built with React and Tailwind CSS that renders SQL code blocks and dynamic data tables.

## 🛠️ Tech Stack

**Frontend:**
- React.js (Vite)
- Tailwind CSS
- Axios & Lucide React

**Backend:**
- Python 3.10+
- FastAPI & Uvicorn
- LangChain & LangGraph
- Google Gemini 1.5 Pro API
- SQLAlchemy & Pandas

**Database:**
- PostgreSQL (Supabase / Neon compatible)

## 📁 Repository Structure

```text
nl2sql-multi-agent/
│
├── backend/                       # FastAPI & LangGraph Backend
│   ├── app/
│   │   ├── agents/                # LangGraph State & Agent Nodes
│   │   ├── api/                   # API Endpoints (Chat, Feedback)
│   │   ├── core/                  # Configurations
│   │   └── database/              # DB Models & Schema Builder Script
│   ├── main.py                    # Server entry point
│   ├── requirements.txt           # Python dependencies
│   └── .env                       # Environment variables
│
├── frontend/                      # ReactJS Frontend
│   ├── src/
│   │   ├── App.jsx                # Main Chat Interface & Logic
│   │   ├── main.jsx               # React entry point
│   │   └── index.css              # Tailwind directives
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
│
└── data/                          # Dataset schemas & evaluation data