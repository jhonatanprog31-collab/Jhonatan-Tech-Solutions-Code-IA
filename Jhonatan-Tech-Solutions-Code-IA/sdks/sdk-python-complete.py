# CHECKPOINT 4 - PARTE 3: SDKs Completos

# sdks/sdk-python/setup.py
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="jhonatan-tech-sdk",
    version="1.0.0",
    author="Jhonatan Tech Solutions",
    author_email="contact@jhonatan-tech.com",
    description="Official Python SDK for Jhonatan Tech Solutions Code IA",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jhonatan-tech/sdk-python",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "pydantic>=1.10.0",
        "python-dotenv>=0.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "flake8>=5.0",
            "mypy>=1.0",
        ],
    },
)

# sdks/sdk-python/jhonatan_tech/__init__.py
from .client import Client
from .exceptions import (
    JhonatanTechException,
    AuthenticationException,
    ValidationException,
    NotFoundException,
    RateLimitException,
)
from .models import (
    CodeGenerationRequest,
    CodeAnalysisResult,
    Project,
    User,
)

__version__ = "1.0.0"
__all__ = [
    "Client",
    "JhonatanTechException",
    "AuthenticationException",
    "ValidationException",
    "NotFoundException",
    "RateLimitException",
    "CodeGenerationRequest",
    "CodeAnalysisResult",
    "Project",
    "User",
]

# sdks/sdk-python/jhonatan_tech/client.py
import requests
from typing import Optional, Dict, Any
from .models import CodeGenerationRequest, CodeAnalysisResult, Project
from .exceptions import (
    JhonatanTechException,
    AuthenticationException,
    ValidationException,
    NotFoundException,
    RateLimitException,
)


class Client:
    """Jhonatan Tech SDK Client"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "http://localhost:8000/api",
        timeout: int = 30,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            })
    
    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Make API request"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method,
                url,
                timeout=self.timeout,
                **kwargs
            )
            
            if response.status_code == 401:
                raise AuthenticationException("Invalid API key")
            elif response.status_code == 422:
                raise ValidationException(response.json().get("detail", "Validation error"))
            elif response.status_code == 404:
                raise NotFoundException("Resource not found")
            elif response.status_code == 429:
                raise RateLimitException("Rate limit exceeded")
            elif response.status_code >= 400:
                raise JhonatanTechException(f"API error: {response.status_code}")
            
            return response.json()
        
        except requests.exceptions.RequestException as e:
            raise JhonatanTechException(f"Request failed: {str(e)}")
    
    def generate_code(
        self,
        prompt: str,
        language: str,
        framework: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate code"""
        return self._request(
            "POST",
            "/v1/agents/generate",
            json={
                "prompt": prompt,
                "language": language,
                "framework": framework,
            }
        )
    
    def analyze_code(
        self,
        code: str,
        language: str,
    ) -> Dict[str, Any]:
        """Analyze code quality"""
        return self._request(
            "POST",
            "/v1/agents/analyze",
            json={
                "code": code,
                "language": language,
            }
        )
    
    def refactor_code(
        self,
        code: str,
        language: str,
        focus: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Refactor code"""
        return self._request(
            "POST",
            "/v1/agents/refactor",
            json={
                "code": code,
                "language": language,
                "focus": focus,
            }
        )
    
    def generate_tests(
        self,
        code: str,
        language: str,
    ) -> Dict[str, Any]:
        """Generate tests"""
        return self._request(
            "POST",
            "/v1/agents/generate-tests",
            json={
                "code": code,
                "language": language,
            }
        )
    
    def generate_documentation(
        self,
        code: str,
        language: str,
    ) -> Dict[str, Any]:
        """Generate documentation"""
        return self._request(
            "POST",
            "/v1/agents/generate-docs",
            json={
                "code": code,
                "language": language,
            }
        )
    
    def get_projects(self) -> Dict[str, Any]:
        """Get user projects"""
        return self._request("GET", "/v1/projects")
    
    def create_project(
        self,
        name: str,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create new project"""
        return self._request(
            "POST",
            "/v1/projects",
            json={
                "name": name,
                "description": description,
            }
        )
    
    def get_project(self, project_id: str) -> Dict[str, Any]:
        """Get project details"""
        return self._request("GET", f"/v1/projects/{project_id}")
    
    def delete_project(self, project_id: str) -> Dict[str, Any]:
        """Delete project"""
        return self._request("DELETE", f"/v1/projects/{project_id}")
    
    def get_history(self, project_id: Optional[str] = None) -> Dict[str, Any]:
        """Get operation history"""
        params = {}
        if project_id:
            params["project_id"] = project_id
        
        return self._request(
            "GET",
            "/v1/history",
            params=params
        )

# sdks/sdk-python/jhonatan_tech/models.py
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class User(BaseModel):
    """User model"""
    id: str
    email: str
    name: str
    created_at: datetime


class Project(BaseModel):
    """Project model"""
    id: str
    name: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class CodeGenerationRequest(BaseModel):
    """Code generation request"""
    prompt: str
    language: str
    framework: Optional[str] = None


class CodeAnalysisResult(BaseModel):
    """Code analysis result"""
    complexity: str
    quality_score: float
    issues: List[Dict[str, Any]]
    recommendations: List[str]


class HistoryItem(BaseModel):
    """History item"""
    id: str
    operation: str
    status: str
    created_at: datetime
    result: Optional[Dict[str, Any]] = None

# sdks/sdk-python/jhonatan_tech/exceptions.py
class JhonatanTechException(Exception):
    """Base exception"""
    pass


class AuthenticationException(JhonatanTechException):
    """Authentication error"""
    pass


class ValidationException(JhonatanTechException):
    """Validation error"""
    pass


class NotFoundException(JhonatanTechException):
    """Resource not found"""
    pass


class RateLimitException(JhonatanTechException):
    """Rate limit exceeded"""
    pass
