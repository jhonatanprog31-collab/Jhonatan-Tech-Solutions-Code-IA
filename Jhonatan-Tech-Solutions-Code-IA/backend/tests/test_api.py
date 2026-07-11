# -*- coding: utf-8 -*-
"""
Comprehensive tests for Jhonatan Tech Solutions IA
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.agents.agent_manager import AgentManager

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "service" in response.json()
        assert "Jhonatan Tech Solutions IA" in response.json()["service"]
    
    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "agents_available" in data
    
    def test_ping_endpoint(self):
        response = client.get("/ping")
        assert response.status_code == 200
        assert response.json()["message"] == "pong"


class TestLanguagesAndAgents:
    """Test language and agent endpoints"""
    
    def test_list_languages(self):
        response = client.get("/api/languages")
        assert response.status_code == 200
        data = response.json()
        assert "languages" in data
        assert "count" in data
        assert len(data["languages"]) > 0
    
    def test_supported_languages(self):
        response = client.get("/api/languages")
        languages = response.json()["languages"]
        expected = ["python", "javascript", "typescript", "go", "java", "csharp", "rust", "php"]
        for lang in expected:
            assert lang in languages
    
    def test_get_language_info(self):
        response = client.get("/api/languages/python")
        assert response.status_code == 200
        data = response.json()
        assert data["language"] == "python"
        assert "templates" in data
        assert "best_practices" in data
        assert "agent" in data
    
    def test_unsupported_language(self):
        response = client.get("/api/languages/cobol")
        assert response.status_code == 404
    
    def test_list_agents(self):
        response = client.get("/api/agents")
        assert response.status_code == 200
        data = response.json()
        assert "total_agents" in data
        assert "agents" in data
        assert data["total_agents"] == 8
    
    def test_get_agent_info(self):
        response = client.get("/api/agents/python")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "language" in data
        assert "version" in data


class TestCodeGeneration:
    """Test code generation endpoints"""
    
    def test_generate_python_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a function to parse JSON",
            "language": "python",
            "complexity": "beginner"
        })
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert "code" in data
        assert data["language"] == "python"
        assert data["status"] == "success"
    
    def test_generate_javascript_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a React component",
            "language": "javascript",
            "complexity": "intermediate"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "javascript"
    
    def test_generate_go_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a goroutine function",
            "language": "go",
            "complexity": "advanced"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "go"
    
    def test_generate_java_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a class with error handling",
            "language": "java"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "java"
    
    def test_generate_csharp_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create an async method",
            "language": "csharp"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "csharp"
    
    def test_generate_rust_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a Result-based error handler",
            "language": "rust"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "rust"
    
    def test_generate_php_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a class with type hints",
            "language": "php"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "php"
    
    def test_generate_typescript_code(self):
        response = client.post("/api/generate", json={
            "prompt": "Create an interface and class",
            "language": "typescript"
        })
        assert response.status_code == 201
        assert response.json()["language"] == "typescript"
    
    def test_generate_with_framework(self):
        response = client.post("/api/generate", json={
            "prompt": "Create a FastAPI endpoint",
            "language": "python",
            "framework": "FastAPI"
        })
        assert response.status_code == 201
        assert "api" in response.json()["code"].lower() or "endpoint" in response.json()["code"].lower()
    
    def test_generate_invalid_prompt(self):
        response = client.post("/api/generate", json={
            "prompt": "hi",  # Too short
            "language": "python"
        })
        assert response.status_code == 422  # Validation error
    
    def test_generate_unsupported_language(self):
        response = client.post("/api/generate", json={
            "prompt": "Generate code",
            "language": "perl"
        })
        assert response.status_code == 400


class TestCodeAnalysis:
    """Test code analysis endpoints"""
    
    def test_analyze_python_code(self):
        code = '''def my_function(arg1, arg2):
    """Function documentation"""
    return arg1 + arg2
'''
        response = client.post("/api/analyze", json={
            "code": code,
            "language": "python"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["language"] == "python"
        assert "analysis" in data
    
    def test_analyze_javascript_code(self):
        code = '''function myFunc(arg1, arg2) {
    return arg1 + arg2;
}'''
        response = client.post("/api/analyze", json={
            "code": code,
            "language": "javascript"
        })
        assert response.status_code == 200
        assert response.json()["language"] == "javascript"


class TestApplications:
    """Test application management endpoints"""
    
    def test_create_app(self):
        response = client.post("/api/apps", json={
            "name": "Test App",
            "description": "A test application",
            "primary_language": "python"
        })
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["name"] == "Test App"
        assert data["primary_language"] == "python"
    
    def test_list_apps(self):
        # Create an app first
        client.post("/api/apps", json={
            "name": "App 1",
            "primary_language": "python"
        })
        
        response = client.get("/api/apps")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "items" in data
    
    def test_create_app_invalid_language(self):
        response = client.post("/api/apps", json={
            "name": "Test App",
            "primary_language": "cobol"
        })
        assert response.status_code == 400


class TestStatus:
    """Test status endpoints"""
    
    def test_api_status(self):
        response = client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "supported_languages" in data
    
    def test_analytics(self):
        response = client.get("/api/analytics")
        assert response.status_code == 200
        data = response.json()
        assert "total_apps" in data
        assert "total_generations" in data
        assert "total_agents" in data


class TestAgentManager:
    """Test Agent Manager directly"""
    
    def test_agent_manager_initialization(self):
        manager = AgentManager()
        assert len(manager.agents) == 8
    
    def test_get_supported_languages(self):
        manager = AgentManager()
        languages = manager.get_supported_languages()
        assert "python" in languages
        assert "javascript" in languages
        assert "go" in languages
    
    def test_generate_code_python(self):
        manager = AgentManager()
        result = manager.generate_code(
            "Create a function",
            "python",
            {"complexity": "beginner"}
        )
        assert "code" in result
        assert result["language"] == "python"
    
    def test_generate_code_all_languages(self):
        manager = AgentManager()
        languages = manager.get_supported_languages()
        
        for lang in languages:
            result = manager.generate_code(
                "Generate code",
                lang,
                {"complexity": "beginner"}
            )
            assert "code" in result
            assert result["language"] == lang


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
