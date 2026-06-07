import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the router from our endpoints file
from app.api.endpoints import router as api_router

# Initialize the FastAPI app
app = FastAPI(
    title="NL2SQL Multi-Agent API",
    description="Backend for the JashDS Hackathon NL2SQL system.",
    version="1.0.0"
)

# Configure CORS for the ReactJS frontend
# In production, replace "*" with your specific Vercel/Netlify URL
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check route
@app.get("/")
def read_root():
    return {"status": "online", "message": "NL2SQL Multi-Agent System is running."}

# Mount the API routes
app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    # Run the server locally on port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)