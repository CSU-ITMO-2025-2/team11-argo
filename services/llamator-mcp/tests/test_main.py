"""
=============================================================================
Unit Tests для Llamator MCP Service
=============================================================================
"""
import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


class TestHealthEndpoints:
    """Tests for health check endpoints"""

    def test_health_endpoint(self, client):
        """Test /health endpoint returns healthy status"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "llamator-mcp"
        assert "version" in data

    def test_ready_endpoint(self, client):
        """Test /ready endpoint returns ready status"""
        response = client.get("/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"


class TestMCPEndpoints:
    """Tests for MCP processing endpoints"""

    def test_process_simple_request(self, client):
        """Test processing a simple MCP request"""
        response = client.post(
            "/api/v1/process",
            json={"prompt": "Hello, world!"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert "Hello, world!" in data["result"]

    def test_process_with_context(self, client):
        """Test processing request with context"""
        response = client.post(
            "/api/v1/process",
            json={
                "prompt": "Test prompt",
                "context": {"key": "value"}
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["metadata"]["context_provided"] is True

    def test_process_without_context(self, client):
        """Test processing request without context"""
        response = client.post(
            "/api/v1/process",
            json={"prompt": "Test prompt"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["metadata"]["context_provided"] is False


class TestRootEndpoint:
    """Tests for root endpoint"""

    def test_root_endpoint(self, client):
        """Test root endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data

