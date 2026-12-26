from contextlib import asynccontextmanager

from fastapi import FastAPI

from opspilot.database.repository import init_db
from opspilot.api.routes import router
from dotenv import load_dotenv
load_dotenv()
import os
print("Agent ID:", os.getenv("LANGSMITH_AGENT_ID"))
print("Environment:", os.getenv("LANGSMITH_AGENT_ENVIRONMENT"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    del app
    init_db()
    yield


app=FastAPI(
    title="OpsPilot API",
    description="AI-powered IT Incident Triage and Resolution Copilot",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)
    
@app.get("/", include_in_schema=False)
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "OpsPilot",
    }