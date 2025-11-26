from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import redis
import os
from dotenv import load_dotenv

from routers import auth, connections, schema, queries, insights, documents
from database import get_redis_client

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    redis_client = get_redis_client()
    yield
    # Shutdown
    redis_client.close()

app = FastAPI(
    title="InsightMate API",
    description="AI-powered data analysis assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(connections.router, prefix="/api/connections", tags=["connections"])
app.include_router(schema.router, prefix="/api/schema", tags=["schema"])
app.include_router(queries.router, prefix="/api/queries", tags=["queries"])
app.include_router(insights.router, prefix="/api/insights", tags=["insights"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"]) 

@app.get("/")
async def root():
    return {"message": "InsightMate API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
