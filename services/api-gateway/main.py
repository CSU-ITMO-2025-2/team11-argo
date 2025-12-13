"""
=============================================================================
API Gateway - Main Application
=============================================================================
"""
import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="API Gateway",
    description="Gateway for team11 microservices",
    version="1.0.0"
)

# Service URLs from environment
LLAMATOR_MCP_URL = os.getenv("LLAMATOR_MCP_URL", "http://llamator-mcp:8080")
HELM_SERVICE_URL = os.getenv("HELM_SERVICE_URL", "http://helm-service:8080")


class HealthResponse(BaseModel):
    status: str
    service: str
    dependencies: dict | None = None


class ProxyRequest(BaseModel):
    service: str
    path: str
    method: str = "GET"
    body: dict | None = None


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        service="api-gateway"
    )


@app.get("/ready", response_model=HealthResponse)
async def ready():
    """Readiness check - also checks downstream services"""
    deps = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            resp = await client.get(f"{LLAMATOR_MCP_URL}/health")
            deps["llamator-mcp"] = "healthy" if resp.status_code == 200 else "unhealthy"
        except Exception:
            deps["llamator-mcp"] = "unreachable"
            
        try:
            resp = await client.get(f"{HELM_SERVICE_URL}/health")
            deps["helm-service"] = "healthy" if resp.status_code == 200 else "unhealthy"
        except Exception:
            deps["helm-service"] = "unreachable"
    
    return HealthResponse(
        status="ready",
        service="api-gateway",
        dependencies=deps
    )


@app.post("/api/proxy")
async def proxy(request: ProxyRequest):
    """Proxy requests to backend services"""
    service_urls = {
        "llamator-mcp": LLAMATOR_MCP_URL,
        "helm-service": HELM_SERVICE_URL
    }
    
    if request.service not in service_urls:
        raise HTTPException(status_code=400, detail=f"Unknown service: {request.service}")
    
    url = f"{service_urls[request.service]}{request.path}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if request.method.upper() == "GET":
                resp = await client.get(url)
            elif request.method.upper() == "POST":
                resp = await client.post(url, json=request.body)
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported method: {request.method}")
            
            return {"status_code": resp.status_code, "data": resp.json()}
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=str(e))


@app.get("/")
async def root():
    return {
        "message": "API Gateway",
        "services": ["llamator-mcp", "helm-service"],
        "docs": "/docs"
    }

