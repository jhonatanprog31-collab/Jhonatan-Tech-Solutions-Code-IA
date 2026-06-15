"""
Test suite for backend API
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.fixture(scope="session")
def test_client():
    """Test client fixture"""
    return client


class TestHealth:
    """Health check tests"""

    def test_health_endpoint(self, test_client):
        """Test health check endpoint"""
        response = test_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "JHONATAN CODE AI"
        assert "timestamp" in data
        assert "version" in data

    def test_ping_endpoint(self, test_client):
        """Test ping endpoint"""
        response = test_client.get("/ping")
        assert response.status_code == 200
        assert response.json()["message"] == "pong"
        assert "timestamp" in response.json()


class TestRoot:
    """Root endpoint tests"""

    def test_root_endpoint(self, test_client):
        """Test root endpoint"""
        response = test_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "JHONATAN TECH SOLUTIONS CODE AI"
        assert "version" in data
        assert data["status"] == "online"
        assert "endpoints" in data


class TestStatus:
    """Status endpoint tests"""

    def test_status_endpoint(self, test_client):
        """Test status endpoint"""
        response = test_client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "operational"
        assert "apps_count" in data
        assert "codes_count" in data
        assert "timestamp" in data


class TestCodeGeneration:
    """Code generation endpoint tests"""

    def test_list_languages(self, test_client):
        """Test list supported languages"""
        response = test_client.get("/api/code/languages")
        assert response.status_code == 200
        data = response.json()
        assert "languages" in data
        assert len(data["languages"]) > 0
        assert "python" in data["languages"]
        assert data["count"] == 8

    def test_generate_code_python(self, test_client):
        """Test code generation for Python"""
        payload = {
            "prompt": "Create a function to add two numbers",
            "language": "python"
        }
        response = test_client.post("/api/generate", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "code" in data
        assert data["language"] == "python"
        assert "created_at" in data
        assert "def solution()" in data["code"]

    def test_generate_code_javascript(self, test_client):
        """Test code generation for JavaScript"""
        payload = {
            "prompt": "Create a function to multiply numbers",
            "language": "javascript"
        }
        response = test_client.post("/api/generate", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["language"] == "javascript"
        assert "function solution()" in data["code"]

    def test_generate_code_with_app_id(self, test_client):
        """Test code generation with app_id"""
        payload = {
            "prompt": "Create a helper function",
            "language": "python",
            "app_id": "test-app-123"
        }
        response = test_client.post("/api/generate", json=payload)
        assert response.status_code == 200

    def test_generate_code_empty_prompt(self, test_client):
        """Test code generation with empty prompt"""
        payload = {
            "prompt": "",
            "language": "python"
        }
        response = test_client.post("/api/generate", json=payload)
        assert response.status_code == 422

    def test_generate_code_unsupported_language(self, test_client):
        """Test code generation with unsupported language"""
        payload = {
            "prompt": "Create a function",
            "language": "cobol"
        }
        response = test_client.post("/api/generate", json=payload)
        assert response.status_code == 200
        # Should default to python template


class TestApps:
    """Apps CRUD endpoint tests"""

    def test_create_app(self, test_client):
        """Test app creation"""
        payload = {
            "name": "Test App",
            "description": "A test application",
            "framework": "python"
        }
        response = test_client.post("/api/apps", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test App"
        assert data["description"] == "A test application"
        assert "id" in data
        assert "created_at" in data

    def test_list_apps(self, test_client):
        """Test app listing"""
        # Create an app first
        test_client.post("/api/apps", json={
            "name": "App 1",
            "description": "First app",
            "framework": "python"
        })
        
        response = test_client.get("/api/apps")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_get_app(self, test_client):
        """Test getting a specific app"""
        # Create an app first
        create_response = test_client.post("/api/apps", json={
            "name": "Get Test App",
            "description": "Testing get",
            "framework": "python"
        })
        app_id = create_response.json()["id"]
        
        response = test_client.get(f"/api/apps/{app_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == app_id
        assert data["name"] == "Get Test App"

    def test_get_nonexistent_app(self, test_client):
        """Test getting non-existent app"""
        response = test_client.get("/api/apps/nonexistent-id")
        assert response.status_code == 404

    def test_delete_app(self, test_client):
        """Test app deletion"""
        # Create an app first
        create_response = test_client.post("/api/apps", json={
            "name": "Delete Test App",
            "framework": "python"
        })
        app_id = create_response.json()["id"]
        
        # Delete it
        response = test_client.delete(f"/api/apps/{app_id}")
        assert response.status_code == 200
        assert response.json()["app_id"] == app_id
        
        # Verify it's deleted
        response = test_client.get(f"/api/apps/{app_id}")
        assert response.status_code == 404

    def test_delete_nonexistent_app(self, test_client):
        """Test deleting non-existent app"""
        response = test_client.delete("/api/apps/nonexistent-id")
        assert response.status_code == 404


class TestGeneratedCode:
    """Generated code endpoint tests"""

    def test_list_codes(self, test_client):
        """Test listing generated codes"""
        response = test_client.get("/api/generated-code")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_code(self, test_client):
        """Test getting a specific code"""
        # Generate code first
        gen_response = test_client.post("/api/generate", json={
            "prompt": "Test function",
            "language": "python"
        })
        code_id = gen_response.json()["id"]
        
        response = test_client.get(f"/api/generated-code/{code_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == code_id

    def test_get_nonexistent_code(self, test_client):
        """Test getting non-existent code"""
        response = test_client.get("/api/generated-code/nonexistent-id")
        assert response.status_code == 404

    def test_delete_code(self, test_client):
        """Test code deletion"""
        # Generate code first
        gen_response = test_client.post("/api/generate", json={
            "prompt": "Test delete",
            "language": "python"
        })
        code_id = gen_response.json()["id"]
        
        # Delete it
        response = test_client.delete(f"/api/generated-code/{code_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        response = test_client.get(f"/api/generated-code/{code_id}")
        assert response.status_code == 404


class TestAnalytics:
    """Analytics endpoint tests"""

    def test_analytics_endpoint(self, test_client):
        """Test analytics endpoint"""
        response = test_client.get("/api/analytics")
        assert response.status_code == 200
        data = response.json()
        assert "total_apps" in data
        assert "total_generations" in data
        assert "frameworks" in data
        assert "languages" in data
        assert "timestamp" in data


class TestErrorHandling:
    """Error handling tests"""

    def test_404_not_found(self, test_client):
        """Test 404 error handling"""
        response = test_client.get("/api/nonexistent")
        assert response.status_code == 404

    def test_method_not_allowed(self, test_client):
        """Test method not allowed"""
        response = test_client.post("/health")
        assert response.status_code == 405

    def test_invalid_json_payload(self, test_client):
        """Test invalid JSON payload"""
        response = test_client.post(
            "/api/apps",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
