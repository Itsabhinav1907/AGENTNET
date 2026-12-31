
from fastapi import FastAPI

from backend.database.connection import Base, engine
from backend.database import models
from backend.agents.routes import router as agent_router


app = FastAPI(
    title="AGENTNET API",
    description="Trusted Multi-Agent Collaboration Network",
    version="1.0.0"
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Register agent routes
app.include_router(agent_router)


@app.get("/")
def home():
    return {
        "project": "AGENTNET",
        "message": "Welcome to AGENTNET",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AGENTNET Backend"
    }
