# -*- coding: utf-8 -*-
"""
FASE 2 - Base Agent Architecture (Abstract Base)

Todos os Language Agents herdam desta classe base.
Implementa padrão Template Method + Strategy.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ComplexityLevel(str, Enum):
    """Code complexity levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


@dataclass
class CodeQuality:
    """Code quality metrics"""
    complexity_score: float  # 0-10
    quality_score: float  # 0-10
    security_score: float  # 0-10
    performance_score: float  # 0-10
    maintainability_score: float  # 0-10
    testability_score: float  # 0-10
    
    @property
    def overall_score(self) -> float:
        """Calculate overall score"""
        return sum([
            self.complexity_score,
            self.quality_score,
            self.security_score,
            self.performance_score,
            self.maintainability_score,
            self.testability_score
        ]) / 6


@dataclass
class GeneratedCode:
    """Generated code result"""
    code: str
    language: str
    framework: Optional[str]
    complexity: ComplexityLevel
    quality: CodeQuality
    explanation: str
    implementation_notes: List[str]
    generated_at: datetime
    model_used: str
    tokens_used: Optional[int] = None


@dataclass
class CodeIssue:
    """Code issue/problem"""
    severity: str  # critical, high, medium, low
    category: str  # security, performance, maintainability, etc
    message: str
    line_number: Optional[int] = None
    suggestion: Optional[str] = None


class BaseAgent(ABC):
    """
    Abstract Base Agent for all language-specific agents.
    
    Implements:
    - Code generation from prompts
    - Code analysis and validation
    - Best practices enforcement
    - Framework-specific patterns
    - Testing & documentation generation
    """
    
    def __init__(self, language: str, framework: Optional[str] = None):
        """
        Initialize agent
        
        Args:
            language: Programming language (python, javascript, etc)
            framework: Specific framework (FastAPI, React, etc)
        """
        self.language = language
        self.framework = framework
        self.logger = logging.getLogger(f"{self.__class__.__name__}")
    
    # ========== ABSTRACT METHODS (Must override) ==========
    
    @abstractmethod
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        """
        Generate production-ready code from prompt.
        
        Args:
            prompt: User's code generation request
            complexity: Complexity level
            include_tests: Generate unit tests
            include_docs: Generate documentation
            
        Returns:
            GeneratedCode object with complete code
        """
        pass
    
    @abstractmethod
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        """
        Analyze code quality and identify issues.
        
        Args:
            code: Code to analyze
            
        Returns:
            Tuple of (CodeQuality, List[CodeIssue])
        """
        pass
    
    @abstractmethod
    def refactor_code(self, code: str, target: str = "performance") -> str:
        """
        Refactor code for target optimization.
        
        Args:
            code: Code to refactor
            target: Optimization target (performance, readability, security, maintainability)
            
        Returns:
            Refactored code
        """
        pass
    
    @abstractmethod
    def get_best_practices(self) -> Dict[str, List[str]]:
        """Get language-specific best practices"""
        pass
    
    @abstractmethod
    def generate_tests(self, code: str) -> str:
        """Generate unit tests for code"""
        pass
    
    @abstractmethod
    def generate_documentation(self, code: str) -> str:
        """Generate documentation/docstrings"""
        pass
    
    @abstractmethod
    def fix_common_issues(self, code: str) -> str:
        """Fix common programming errors"""
        pass
    
    @abstractmethod
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        """Suggest architecture for project"""
        pass
    
    # ========== TEMPLATE METHODS (Override if needed) ==========
    
    def generate_complete_project(
        self,
        description: str,
        project_type: str = "api",  # api, web, cli, lib, etc
        include_docker: bool = True,
        include_ci_cd: bool = True
    ) -> Dict[str, str]:
        """
        Generate complete project structure.
        
        Args:
            description: Project description
            project_type: Type of project to generate
            include_docker: Include Docker setup
            include_ci_cd: Include CI/CD pipeline
            
        Returns:
            Dict with {filename: content}
        """
        logger.info(f"Generating {project_type} project in {self.language}")
        
        files = {}
        
        # Main code
        main_prompt = f"Create a {project_type} application in {self.language}: {description}"
        generated = self.generate_code(main_prompt, include_tests=True, include_docs=True)
        files["main.py" if self.language == "python" else "main.js"] = generated.code
        
        # Tests
        files["test_main.py" if self.language == "python" else "main.test.js"] = self.generate_tests(generated.code)
        
        # Documentation
        files["README.md"] = self.generate_documentation(generated.code)
        
        # Architecture suggestion
        architecture = self.suggest_architecture(description)
        files["ARCHITECTURE.md"] = self._format_architecture(architecture)
        
        # Docker if requested
        if include_docker:
            files["Dockerfile"] = self._generate_dockerfile()
            files["docker-compose.yml"] = self._generate_docker_compose()
            files[".dockerignore"] = self._generate_dockerignore()
        
        # CI/CD if requested
        if include_ci_cd:
            files[".github/workflows/ci.yml"] = self._generate_github_actions()
        
        # Dependencies
        if self.language == "python":
            files["requirements.txt"] = self._generate_requirements()
        elif self.language in ["javascript", "typescript"]:
            files["package.json"] = self._generate_package_json()
        
        return files
    
    def validate_syntax(self, code: str) -> Tuple[bool, List[str]]:
        """
        Validate code syntax.
        
        Returns:
            Tuple of (is_valid, errors)
        """
        # Override in subclasses for real validation
        return True, []
    
    def explain_code(self, code: str) -> str:
        """Provide human-readable explanation of code"""
        return "Code explanation placeholder"
    
    # ========== HELPER METHODS ==========
    
    def _format_architecture(self, architecture: Dict[str, Any]) -> str:
        """Format architecture dictionary to markdown"""
        return f"# Architecture\n\n{architecture}"
    
    def _generate_dockerfile(self) -> str:
        """Generate Dockerfile for language"""
        return "# Dockerfile placeholder"
    
    def _generate_docker_compose(self) -> str:
        """Generate docker-compose.yml"""
        return "# docker-compose.yml placeholder"
    
    def _generate_dockerignore(self) -> str:
        """Generate .dockerignore"""
        return "# .dockerignore placeholder"
    
    def _generate_github_actions(self) -> str:
        """Generate GitHub Actions CI/CD"""
        return "# CI/CD placeholder"
    
    def _generate_requirements(self) -> str:
        """Generate requirements.txt"""
        return ""
    
    def _generate_package_json(self) -> str:
        """Generate package.json"""
        return "{}"
    
    def _format_issues(self, issues: List[CodeIssue]) -> str:
        """Format issues as readable text"""
        return "\n".join([f"- {issue.severity}: {issue.message}" for issue in issues])
    
    # ========== COMMON PATTERNS ==========
    
    def get_framework_info(self) -> Dict[str, Any]:
        """Get framework-specific information"""
        return {
            "language": self.language,
            "framework": self.framework,
            "version": "1.0",
            "features": []
        }
    
    def get_testing_frameworks(self) -> List[str]:
        """Get available testing frameworks"""
        return []
    
    def get_package_managers(self) -> List[str]:
        """Get available package managers"""
        return []
    
    def get_linters(self) -> List[str]:
        """Get available linters"""
        return []
    
    def get_formatters(self) -> List[str]:
        """Get available code formatters"""
        return []


class AgentRegistry:
    """
    Registry for all available agents.
    Implements Factory pattern.
    """
    
    _agents: Dict[str, type] = {}
    
    @classmethod
    def register(cls, language: str, agent_class: type):
        """Register an agent"""
        cls._agents[language.lower()] = agent_class
        logger.info(f"Registered agent for {language}")
    
    @classmethod
    def get_agent(cls, language: str, framework: Optional[str] = None) -> BaseAgent:
        """Get agent instance for language"""
        agent_class = cls._agents.get(language.lower())
        if not agent_class:
            raise ValueError(f"No agent registered for language: {language}")
        return agent_class(framework=framework)
    
    @classmethod
    def list_languages(cls) -> List[str]:
        """List all supported languages"""
        return list(cls._agents.keys())
    
    @classmethod
    def get_all_agents(cls) -> Dict[str, type]:
        """Get all registered agents"""
        return cls._agents.copy()
