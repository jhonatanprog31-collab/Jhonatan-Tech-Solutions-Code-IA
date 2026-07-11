# -*- coding: utf-8 -*-
"""
conftest.py - Pytest fixtures and configuration - MOCKED FOR TEST ENV

Fixtures compartilhadas para todos os testes.
Para testes reais de banco, usar PostgreSQL através de docker-compose.
"""

import pytest
import asyncio
from typing import Generator
from unittest.mock import MagicMock, AsyncMock, patch

from fastapi.testclient import TestClient
from app.main import app


# ============================================================================
# MOCKED FIXTURES (Para evitar UUID/SQLite conflicts)
# ============================================================================

@pytest.fixture
def test_db_session():
    """Mock database session - avoids SQLite UUID issues"""
    mock_session = MagicMock()
    return mock_session


@pytest.fixture
def test_user():
    """Create test user with mocked UUID"""
    return MagicMock(
        id="550e8400-e29b-41d4-a716-446655440000",
        email="test@example.com",
        full_name="Test User",
        is_active=True,
        is_verified=True,
        is_admin=False,
    )


@pytest.fixture
def test_admin_user():
    """Create test admin user with mocked UUID"""
    return MagicMock(
        id="550e8400-e29b-41d4-a716-446655440001",
        email="admin@example.com",
        full_name="Admin User",
        is_active=True,
        is_verified=True,
        is_admin=True,
    )


@pytest.fixture
def test_access_token(test_user):
    """Create test access token"""
    from app.core.security import create_access_token
    return create_access_token(data={"sub": str(test_user.id)})


@pytest.fixture
def auth_headers(test_access_token):
    """Create authorization headers"""
    return {"Authorization": f"Bearer {test_access_token}"}


@pytest.fixture
def admin_auth_headers(test_admin_user):
    """Create admin authorization headers"""
    from app.core.security import create_access_token
    token = create_access_token(data={"sub": str(test_admin_user.id)})
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# API FIXTURES
# ============================================================================

@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


# ============================================================================
# MOCK FIXTURES
# ============================================================================

@pytest.fixture
def mock_orchestrator():
    """Create mock orchestrator"""
    mock = MagicMock()
    mock.get_supported_languages.return_value = [
        "python", "javascript", "go", "java", "csharp", "php", "rust", "typescript"
    ]
    mock.generate_code.return_value = MagicMock(
        code="def test(): pass",
        language="python",
        quality=MagicMock(overall_score=8.5)
    )
    return mock


@pytest.fixture
def mock_pipeline():
    """Create mock pipeline"""
    mock = MagicMock()
    mock.execute_full_pipeline.return_value = {
        "status": "completed",
        "final_code": "code",
        "tests": "tests",
        "documentation": "docs",
        "quality_score": 8.5,
        "stages": {}
    }
    return mock


@pytest.fixture
def mock_email_service():
    """Create mock email service"""
    mock = AsyncMock()
    mock.send_verification_email = AsyncMock(return_value={"success": True})
    mock.send_password_reset_email = AsyncMock(return_value={"success": True})
    mock.send_payment_confirmation_email = AsyncMock(return_value={"success": True})
    return mock


@pytest.fixture
def mock_payment_service():
    """Create mock payment service"""
    mock = MagicMock()
    mock.create_payment.return_value = {
        "success": True,
        "payment_intent_id": "pi_test123",
        "client_secret": "secret123"
    }
    mock.create_subscription.return_value = {
        "success": True,
        "subscription_id": "sub_test123",
        "status": "active"
    }
    return mock


# ============================================================================
# ASYNC FIXTURES
# ============================================================================

@pytest.fixture
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ============================================================================
# MARKERS
# ============================================================================

def pytest_configure(config):
    """Register custom markers"""
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "e2e: mark test as end-to-end test")
    config.addinivalue_line("markers", "performance: mark test as performance test")
    config.addinivalue_line("markers", "security: mark test as security test")


# ============================================================================
# HOOKS
# ============================================================================

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Add test result metadata"""
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        if rep.failed:
            # Can log failures here
            pass


def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    for item in items:
        # Add default markers
        if "test_" in item.nodeid:
            if "integration" not in item.keywords and "e2e" not in item.keywords:
                item.add_marker(pytest.mark.unit)
