"""
Test package initialization - MOCKED FOR TEST ENV

Use mocks para evitar UUID/SQLite issues.
Para testes reais de integração, usar docker-compose com PostgreSQL real.
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from unittest.mock import MagicMock
from app.main import app
from fastapi.testclient import TestClient


def mock_get_db():
    """Mock database session"""
    return MagicMock()


# Override get_db with mock
from app.core.database import get_db
app.dependency_overrides[get_db] = mock_get_db


@pytest.fixture(scope="session")
def test_db():
    """Mock database fixture"""
    yield MagicMock()


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)
