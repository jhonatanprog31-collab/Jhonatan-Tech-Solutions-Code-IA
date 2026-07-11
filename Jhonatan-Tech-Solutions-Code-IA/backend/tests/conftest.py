# -*- coding: utf-8 -*-
"""
conftest.py - Pytest fixtures and configuration

Fixtures compartilhadas para todos os testes.
"""

import pytest
import asyncio
from typing import Generator
from unittest.mock import MagicMock, AsyncMock

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.user_auth import User
from app.core.security import create_access_token
from fastapi.testclient import TestClient


# ============================================================================
# DATABASE FIXTURES
# ============================================================================

@pytest.fixture(scope="session")
def test_db_engine():
    """Create test database engine"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_db_session(test_db_engine) -> Generator[Session, None, None]:
    """Create test database session"""
    connection = test_db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(autocommit=False, autoflush=False, bind=connection)()

    # Override get_db for tests
    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield session
    session.close()
    transaction.rollback()
    connection.close()


# ============================================================================
# USER FIXTURES
# ============================================================================

@pytest.fixture
def test_user(test_db_session: Session) -> User:
    """Create test user"""
    user = User(
        id="test-user-123",
        email="test@example.com",
        full_name="Test User",
        hashed_password="hashed_password",
        is_active=True,
        is_verified=True,
        is_admin=False,
    )
    test_db_session.add(user)
    test_db_session.commit()
    test_db_session.refresh(user)
    return user


@pytest.fixture
def test_admin_user(test_db_session: Session) -> User:
    """Create test admin user"""
    admin = User(
        id="test-admin-123",
        email="admin@example.com",
        full_name="Admin User",
        hashed_password="hashed_password",
        is_active=True,
        is_verified=True,
        is_admin=True,
    )
    test_db_session.add(admin)
    test_db_session.commit()
    test_db_session.refresh(admin)
    return admin


# ============================================================================
# AUTHENTICATION FIXTURES
# ============================================================================

@pytest.fixture
def test_access_token(test_user: User) -> str:
    """Create test access token"""
    return create_access_token(data={"sub": str(test_user.id)})


@pytest.fixture
def auth_headers(test_access_token: str) -> dict:
    """Create authorization headers"""
    return {"Authorization": f"Bearer {test_access_token}"}


@pytest.fixture
def admin_auth_headers(test_admin_user: User) -> dict:
    """Create admin authorization headers"""
    token = create_access_token(data={"sub": str(test_admin_user.id)})
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# API FIXTURES
# ============================================================================

@pytest.fixture
def client(test_db_session: Session) -> TestClient:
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
