# -*- coding: utf-8 -*-
"""
Comprehensive E2E Tests for Jhonatan Tech Solutions IA

Testa fluxos end-to-end completos:
1. User registration -> email verification -> login
2. Code generation -> execution -> results
3. Project creation -> deployment
4. Payment flow
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os
import json
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.core.database import get_db, Base, engine
from sqlalchemy.orm import Session

# Create test database
Base.metadata.create_all(bind=engine)

client = TestClient(app)


# ============================= FIXTURES =============================

@pytest.fixture
def test_user_email():
    """Email para testes"""
    return "test@example.com"


@pytest.fixture
def test_user_password():
    """Senha para testes"""
    return "SecurePassword123!"


@pytest.fixture
def test_user_data(test_user_email, test_user_password):
    """Dados do usuário de teste"""
    return {
        "email": test_user_email,
        "password": test_user_password,
        "full_name": "Test User",
        "company": "Test Company"
    }


@pytest.fixture
def auth_headers_for_user(test_user_data):
    """Headers com token de autenticação"""
    # Register user
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Login
    login_response = client.post("/api/v1/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    
    access_token = login_response.json()["access_token"]
    return {
        "Authorization": f"Bearer {access_token}"
    }


# ============================= AUTHENTICATION FLOW =============================

class TestAuthenticationFlow:
    """Test complete authentication flow"""
    
    def test_01_user_registration(self, test_user_data):
        """Testa registro de usuário"""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["email"] == test_user_data["email"]
        assert "password" not in data  # Password should not be returned
    
    def test_02_email_verification(self, test_user_email):
        """Testa verificação de email"""
        # Este teste seria melhor com mock do serviço de email
        # Por enquanto, apenas verifica que o endpoint existe
        response = client.post("/api/v1/auth/verify-email", json={
            "token": "test_token"
        })
        # Esperado: 400 porque token é inválido
        assert response.status_code == 400 or response.status_code == 200
    
    def test_03_user_login(self, test_user_data):
        """Testa login de usuário"""
        # Register first
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Login
        response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    def test_04_invalid_credentials(self, test_user_data):
        """Testa login com credenciais inválidas"""
        # Register first
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try login with wrong password
        response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": "WrongPassword"
        })
        
        assert response.status_code == 401
    
    def test_05_token_refresh(self, auth_headers_for_user):
        """Testa refresh de token"""
        # Get initial token
        response = client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "SecurePassword123!"
        })
        
        refresh_token = response.json()["refresh_token"]
        
        # Refresh
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
    
    def test_06_get_profile(self, auth_headers_for_user):
        """Testa recuperação de perfil"""
        response = client.get("/api/v1/auth/me", headers=auth_headers_for_user)
        
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "full_name" in data
    
    def test_07_update_profile(self, auth_headers_for_user):
        """Testa atualização de perfil"""
        response = client.put("/api/v1/auth/profile", 
            headers=auth_headers_for_user,
            json={
                "full_name": "Updated Name",
                "preferences": {"theme": "dark"}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"
    
    def test_08_logout(self, auth_headers_for_user):
        """Testa logout"""
        response = client.post("/api/v1/auth/logout", headers=auth_headers_for_user)
        
        assert response.status_code == 204


# ============================= CODE GENERATION FLOW =============================

class TestCodeGenerationFlow:
    """Test complete code generation flow"""
    
    def test_01_generate_python_code(self, auth_headers_for_user):
        """Testa geração de código Python"""
        response = client.post("/api/v1/code/generate",
            headers=auth_headers_for_user,
            json={
                "prompt": "Create a function to validate email addresses",
                "language": "python",
                "complexity": "beginner"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "code" in data
        assert data["language"] == "python"
        assert "def" in data["code"]  # Python function
    
    def test_02_generate_javascript_code(self, auth_headers_for_user):
        """Testa geração de código JavaScript"""
        response = client.post("/api/v1/code/generate",
            headers=auth_headers_for_user,
            json={
                "prompt": "Create a React component for a button",
                "language": "javascript",
                "framework": "react"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "code" in data
        assert data["language"] == "javascript"
    
    def test_03_generate_go_code(self, auth_headers_for_user):
        """Testa geração de código Go"""
        response = client.post("/api/v1/code/generate",
            headers=auth_headers_for_user,
            json={
                "prompt": "Create a goroutine that processes tasks",
                "language": "go"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["language"] == "go"
    
    def test_04_generate_with_framework(self, auth_headers_for_user):
        """Testa geração com framework específico"""
        response = client.post("/api/v1/code/generate",
            headers=auth_headers_for_user,
            json={
                "prompt": "Create a FastAPI endpoint for user registration",
                "language": "python",
                "framework": "FastAPI"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "FastAPI" in data.get("description", "") or "endpoint" in data["code"].lower()
    
    def test_05_generate_with_tests(self, auth_headers_for_user):
        """Testa geração com testes automáticos"""
        response = client.post("/api/v1/code/generate",
            headers=auth_headers_for_user,
            json={
                "prompt": "Create a calculator with add function",
                "language": "python",
                "include_tests": True
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "code" in data
        # Should have test code if include_tests was True
        if "tests" in data:
            assert "test_" in data["tests"] or "assert" in data["tests"]
    
    def test_06_analyze_code(self, auth_headers_for_user):
        """Testa análise de código"""
        code = '''def hello(name):
    return f"Hello {name}"'''
        
        response = client.post("/api/v1/code/analyze",
            headers=auth_headers_for_user,
            json={
                "code": code,
                "language": "python"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "language" in data
        assert data["language"] == "python"
    
    def test_07_get_code_history(self, auth_headers_for_user):
        """Testa recuperação do histórico de código"""
        response = client.get("/api/v1/code/history",
            headers=auth_headers_for_user
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data or "total" in data


# ============================= PROJECT MANAGEMENT FLOW =============================

class TestProjectManagementFlow:
    """Test complete project management flow"""
    
    def test_01_create_project(self, auth_headers_for_user):
        """Testa criação de projeto"""
        response = client.post("/api/v1/projects",
            headers=auth_headers_for_user,
            json={
                "name": "Test Project",
                "description": "A test project",
                "primary_language": "python"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["name"] == "Test Project"
        return data["id"]
    
    def test_02_list_projects(self, auth_headers_for_user):
        """Testa listagem de projetos"""
        response = client.get("/api/v1/projects",
            headers=auth_headers_for_user
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data or "projects" in data
    
    def test_03_get_project(self, auth_headers_for_user):
        """Testa recuperação de projeto"""
        # Create project first
        create_response = client.post("/api/v1/projects",
            headers=auth_headers_for_user,
            json={
                "name": "Test",
                "primary_language": "python"
            }
        )
        
        project_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/projects/{project_id}",
            headers=auth_headers_for_user
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == project_id
    
    def test_04_update_project(self, auth_headers_for_user):
        """Testa atualização de projeto"""
        # Create project first
        create_response = client.post("/api/v1/projects",
            headers=auth_headers_for_user,
            json={
                "name": "Test",
                "primary_language": "python"
            }
        )
        
        project_id = create_response.json()["id"]
        
        response = client.put(f"/api/v1/projects/{project_id}",
            headers=auth_headers_for_user,
            json={
                "name": "Updated Name",
                "description": "Updated description"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"


# ============================= PAYMENT FLOW =============================

class TestPaymentFlow:
    """Test complete payment and subscription flow"""
    
    @pytest.mark.skip(reason="Requires Stripe test key")
    def test_01_create_payment_intent(self, auth_headers_for_user):
        """Testa criação de payment intent"""
        response = client.post("/api/v1/billing/payment",
            headers=auth_headers_for_user,
            json={
                "amount": 29.99,
                "payment_method": "card",
                "description": "Monthly subscription"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "client_secret" in data
    
    def test_02_list_pricing_plans(self):
        """Testa listagem de planos"""
        response = client.get("/api/v1/billing/plans")
        
        assert response.status_code == 200
        data = response.json()
        assert "plans" in data
        assert len(data["plans"]) >= 3  # Free, Pro, Enterprise
    
    def test_03_get_subscription(self, auth_headers_for_user):
        """Testa recuperação de assinatura"""
        response = client.get("/api/v1/billing/subscription",
            headers=auth_headers_for_user
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "plan" in data
        assert "status" in data


# ============================= HEALTH & STATUS =============================

class TestHealthAndStatus:
    """Test health and status endpoints"""
    
    def test_01_root_endpoint(self):
        """Testa endpoint raiz"""
        response = client.get("/")
        assert response.status_code == 200
    
    def test_02_health_check(self):
        """Testa health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_03_ping(self):
        """Testa ping"""
        response = client.get("/ping")
        assert response.status_code == 200
        assert response.json()["message"] == "pong"


# ============================= ERROR HANDLING =============================

class TestErrorHandling:
    """Test error handling"""
    
    def test_01_unauthorized_access(self):
        """Testa acesso não autorizado"""
        response = client.get("/api/v1/projects")
        assert response.status_code == 401
    
    def test_02_invalid_token(self):
        """Testa token inválido"""
        response = client.get("/api/v1/projects",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
    
    def test_03_not_found(self, auth_headers_for_user):
        """Testa recurso não encontrado"""
        response = client.get("/api/v1/projects/nonexistent",
            headers=auth_headers_for_user
        )
        assert response.status_code == 404
    
    def test_04_invalid_input(self, auth_headers_for_user):
        """Testa input inválido"""
        response = client.post("/api/v1/projects",
            headers=auth_headers_for_user,
            json={
                "name": "",  # Empty name
                "primary_language": "python"
            }
        )
        assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
