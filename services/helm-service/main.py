"""
=============================================================================
Helm Service - Main Application
=============================================================================
"""
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Helm Service",
    description="Service for managing Helm charts",
    version="1.0.0"
)


class HealthResponse(BaseModel):
    status: str
    service: str


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy", service="helm-service")


@app.get("/ready", response_model=HealthResponse)
async def ready():
    return HealthResponse(status="ready", service="helm-service")


@app.get("/")
async def root():
    return {"message": "Helm Service", "docs": "/docs"}

