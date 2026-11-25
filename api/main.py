
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from mangum import Mangum

from app.agent import AgentCore


# Initialize FastAPI
app = FastAPI(
    title="Cloud-Native Agentic AI API",
    description="Secure AI agent with guardrails, tool orchestration and audit logging.",
    version="1.0.0"
)


# Initialize the AI agent
agent = AgentCore()


# Request schema
class ChatRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="Message sent to the AI agent."
    )


# Response schema
class ChatResponse(BaseModel):

    response: str


# Root endpoint
@app.get("/")
def root():

    return {
        "message": "Cloud-Native Agentic AI API is running.",
        "status": "active"
    }


# Health check endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "agent-api"
    }


# Chat endpoint
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:

        response = agent.chat(request.message)

        return ChatResponse(
            response=response
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing your request."
        )
handler = Mangum(app)
