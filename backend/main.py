from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
from agent import Agent

app = FastAPI(title="Payment Agent API")

# Configure CORS to allow the React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"], # React/Vite default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store
sessions: dict[str, Agent] = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ResetRequest(BaseModel):
    session_id: str

@app.get("/")
def health_check():
    return {"status": "API is running"}

@app.post("/api/chat")
def chat(request: ChatRequest):
    session_id = request.session_id
    
    if session_id not in sessions:
        sessions[session_id] = Agent()
        
    agent = sessions[session_id]
    
    try:
        result = agent.next(request.message)
        return {
            "message": result["message"],
            "session_ended": getattr(agent, "session_ended", False)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reset")
def reset(request: ResetRequest):
    sessions[request.session_id] = Agent()
    return {"status": "reset_successful"}

if __name__ == "__main__":
    import uvicorn
    print("Starting FastAPI server on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)