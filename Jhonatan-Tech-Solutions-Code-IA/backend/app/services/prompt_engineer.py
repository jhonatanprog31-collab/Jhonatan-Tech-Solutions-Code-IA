# -*- coding: utf-8 -*-
"""
FASE 2 - Prompt Templates & Engineering Framework

Sistema de templates de prompts otimizados para:
- Diferentes linguagens de programação
- Diferentes tipos de projeto
- Diferentes níveis de complexidade
- Diferentes frameworks e arquiteturas
"""

from typing import Dict, List, Optional, Any, Callable, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class PromptTemplate:
    """Prompt template definition"""
    name: str
    description: str
    category: str  # backend, frontend, mobile, lib, api, etc
    language: str
    framework: Optional[str]
    complexity_levels: Dict[str, str]  # beginner, intermediate, advanced
    variables: List[str]
    best_practices: List[str]
    examples: List[str]


class PromptLibrary:
    """Library of prompt templates"""
    
    def __init__(self):
        self.templates: Dict[str, PromptTemplate] = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load all templates"""
        self.templates = {
            "fastapi_api": self._template_fastapi_api(),
            "django_backend": self._template_django_backend(),
            "react_web": self._template_react_web(),
            "nextjs_fullstack": self._template_nextjs_fullstack(),
            "rest_api": self._template_rest_api(),
            "graphql_api": self._template_graphql_api(),
            "cli_tool": self._template_cli_tool(),
            "library": self._template_library(),
            "microservice": self._template_microservice(),
            "mobile_app": self._template_mobile_app(),
        }
    
    def _template_fastapi_api(self) -> PromptTemplate:
        """FastAPI API template"""
        return PromptTemplate(
            name="FastAPI REST API",
            description="Production-ready FastAPI REST API",
            category="backend",
            language="python",
            framework="FastAPI",
            complexity_levels={
                "beginner": """Create a simple FastAPI application with:
- Basic GET and POST endpoints
- Simple data models using Pydantic
- Error handling
- CORS configuration
- Health check endpoint""",
                "intermediate": """Create a production-ready FastAPI API with:
- RESTful endpoints (CRUD operations)
- Database integration (PostgreSQL + SQLAlchemy)
- JWT authentication
- Input validation and error handling
- Structured logging
- OpenAPI/Swagger documentation
- Unit tests with pytest""",
                "advanced": """Create an enterprise FastAPI API with:
- Advanced REST architecture with versioning
- Async database operations
- Complex business logic with services
- JWT + refresh token authentication
- Role-based access control (RBAC)
- Rate limiting and throttling
- Comprehensive error handling and validation
- Database migrations (Alembic)
- Background jobs (Celery)
- API caching strategy
- Monitoring and observability
- Full test coverage (unit, integration, e2e)
- Docker deployment setup"""
            },
            variables=["project_name", "description", "entities", "features"],
            best_practices=[
                "Use async/await for I/O operations",
                "Implement proper error handling with custom exceptions",
                "Use Pydantic for request/response validation",
                "Structure code in layers (routers, services, models)",
                "Add comprehensive logging",
                "Document API endpoints with OpenAPI specs",
                "Implement CORS properly",
                "Use environment variables for configuration",
                "Test everything (unit, integration, e2e)",
                "Use type hints throughout"
            ],
            examples=[
                "User management API with registration and login",
                "E-commerce product catalog API",
                "Task management API with authentication",
                "Analytics data collection API",
                "File upload and processing API"
            ]
        )
    
    def _template_django_backend(self) -> PromptTemplate:
        """Django backend template"""
        return PromptTemplate(
            name="Django Web Application",
            description="Full-featured Django web application",
            category="backend",
            language="python",
            framework="Django",
            complexity_levels={
                "beginner": "Simple Django app with basic models and views",
                "intermediate": "Django REST API with authentication and permissions",
                "advanced": "Enterprise Django with microservices, celery tasks, and advanced permissions"
            },
            variables=["project_name", "description", "models"],
            best_practices=["Use class-based views", "Leverage Django ORM", "Test with pytest-django"],
            examples=["Blog platform", "CMS", "E-learning platform"]
        )
    
    def _template_react_web(self) -> PromptTemplate:
        """React web app template"""
        return PromptTemplate(
            name="React Web Application",
            description="Modern React web application",
            category="frontend",
            language="javascript",
            framework="React",
            complexity_levels={
                "beginner": "Simple React component with hooks",
                "intermediate": "Full React app with routing, state management, and API integration",
                "advanced": "Enterprise React with Redux, TypeScript, comprehensive testing, and PWA"
            },
            variables=["project_name", "description", "pages", "features"],
            best_practices=[
                "Use functional components with hooks",
                "Implement proper state management",
                "Separate concerns (components, services, utils)",
                "Use TypeScript for type safety",
                "Implement proper error boundaries",
                "Optimize performance (code splitting, lazy loading)",
                "Test with React Testing Library and Jest",
                "Accessible UI (WCAG compliance)"
            ],
            examples=[
                "E-commerce storefront",
                "Project management dashboard",
                "Social media feed",
                "Analytics dashboard",
                "Real-time chat application"
            ]
        )
    
    def _template_nextjs_fullstack(self) -> PromptTemplate:
        """Next.js full-stack template"""
        return PromptTemplate(
            name="Next.js Full-Stack Application",
            description="Complete Next.js full-stack application",
            category="fullstack",
            language="typescript",
            framework="Next.js",
            complexity_levels={
                "beginner": "Simple Next.js app with pages and API routes",
                "intermediate": "Full-stack app with database, authentication, and API routes",
                "advanced": "Enterprise Next.js with ORM, middleware, background jobs, and deployment"
            },
            variables=["project_name", "description", "features"],
            best_practices=[
                "Use TypeScript for type safety",
                "Implement API routes properly",
                "Use database (Prisma ORM recommended)",
                "Implement authentication (NextAuth)",
                "Optimize images and performance",
                "Use ISR and SSG where appropriate",
                "Implement error handling and logging",
                "Test comprehensively"
            ],
            examples=[
                "SaaS application",
                "Blog with comments",
                "Marketplace platform",
                "Project collaboration tool",
                "Analytics platform"
            ]
        )
    
    def _template_rest_api(self) -> PromptTemplate:
        """Generic REST API template"""
        return PromptTemplate(
            name="REST API (Generic)",
            description="RESTful API in any language",
            category="api",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple REST API with basic CRUD operations",
                "intermediate": "REST API with authentication, validation, and error handling",
                "advanced": "Enterprise REST API with versioning, caching, rate limiting, and monitoring"
            },
            variables=["language", "framework", "resources", "operations"],
            best_practices=[
                "Follow REST principles (GET, POST, PUT, DELETE)",
                "Use proper HTTP status codes",
                "Implement pagination for list endpoints",
                "Use authentication (JWT or OAuth)",
                "Version your API (/v1, /v2)",
                "Document with OpenAPI/Swagger",
                "Implement error handling",
                "Use idempotent operations where possible"
            ],
            examples=[
                "User management API",
                "Blog API",
                "E-commerce API",
                "Task management API",
                "Notification API"
            ]
        )
    
    def _template_graphql_api(self) -> PromptTemplate:
        """GraphQL API template"""
        return PromptTemplate(
            name="GraphQL API",
            description="GraphQL API for efficient data queries",
            category="api",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple GraphQL schema with basic queries",
                "intermediate": "GraphQL API with mutations, subscriptions, and authentication",
                "advanced": "Enterprise GraphQL with N+1 optimization, caching, and scalability"
            },
            variables=["schema", "types", "queries", "mutations"],
            best_practices=[
                "Design efficient GraphQL schema",
                "Implement proper error handling",
                "Use subscriptions for real-time features",
                "Optimize queries (avoid N+1)",
                "Implement authentication and authorization",
                "Use DataLoader for batch loading",
                "Document schema properly",
                "Implement rate limiting"
            ],
            examples=[
                "Social media API",
                "E-commerce GraphQL",
                "Analytics API",
                "CMS API",
                "Real-time chat API"
            ]
        )
    
    def _template_cli_tool(self) -> PromptTemplate:
        """CLI tool template"""
        return PromptTemplate(
            name="Command-Line Tool",
            description="Useful CLI utility",
            category="cli",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple CLI with basic commands",
                "intermediate": "CLI with multiple commands, options, and config file support",
                "advanced": "Enterprise CLI with plugins, progress tracking, logging, and updates"
            },
            variables=["tool_name", "commands", "options"],
            best_practices=[
                "Use argument parser for options",
                "Provide clear help messages",
                "Support configuration files",
                "Implement progress indicators",
                "Add verbose and debug modes",
                "Use exit codes properly",
                "Implement error handling",
                "Support piping and redirection"
            ],
            examples=[
                "Deployment tool",
                "Database migration tool",
                "Code generator",
                "Build tool",
                "Development server"
            ]
        )
    
    def _template_library(self) -> PromptTemplate:
        """Reusable library template"""
        return PromptTemplate(
            name="Reusable Library",
            description="Publish package/library for others to use",
            category="library",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple utility library with basic functions",
                "intermediate": "Well-documented library with tests and examples",
                "advanced": "Enterprise library with versioning, backwards compatibility, and plugin system"
            },
            variables=["library_name", "purpose", "exports"],
            best_practices=[
                "Clear and focused API",
                "Comprehensive documentation",
                "Full test coverage",
                "Semantic versioning",
                "Example code",
                "Changelog",
                "Type definitions",
                "License information"
            ],
            examples=[
                "Utility library",
                "Data validation library",
                "UI component library",
                "Authentication library",
                "Testing utilities"
            ]
        )
    
    def _template_microservice(self) -> PromptTemplate:
        """Microservice template"""
        return PromptTemplate(
            name="Microservice",
            description="Individual microservice for distributed system",
            category="microservice",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple service with single responsibility",
                "intermediate": "Service with database, message queue, and health checks",
                "advanced": "Enterprise microservice with service mesh, tracing, and resilience patterns"
            },
            variables=["service_name", "responsibility", "dependencies"],
            best_practices=[
                "Single responsibility principle",
                "Async communication with message queues",
                "Service discovery support",
                "Health checks and liveness probes",
                "Proper logging and tracing",
                "Configuration via environment variables",
                "Graceful shutdown",
                "Container-ready"
            ],
            examples=[
                "User service",
                "Payment service",
                "Notification service",
                "Email service",
                "File processing service"
            ]
        )
    
    def _template_mobile_app(self) -> PromptTemplate:
        """Mobile application template"""
        return PromptTemplate(
            name="Mobile Application",
            description="iOS/Android mobile application",
            category="mobile",
            language="",
            framework=None,
            complexity_levels={
                "beginner": "Simple mobile screen with basic UI",
                "intermediate": "Full mobile app with navigation and API integration",
                "advanced": "Enterprise mobile with offline support, animations, and push notifications"
            },
            variables=["app_name", "description", "features"],
            best_practices=[
                "Responsive design for all screen sizes",
                "Touch-optimized UI",
                "Offline capability",
                "Battery and network awareness",
                "Proper error handling",
                "User authentication",
                "Data persistence",
                "Performance optimization"
            ],
            examples=[
                "E-commerce mobile app",
                "Social media app",
                "Fitness tracking app",
                "Productivity app",
                "News reader app"
            ]
        )
    
    def get_template(self, template_id: str) -> Optional[PromptTemplate]:
        """Get template by ID"""
        return self.templates.get(template_id)
    
    def list_templates(self, category: Optional[str] = None) -> List[PromptTemplate]:
        """List all templates, optionally filtered by category"""
        templates = list(self.templates.values())
        if category:
            templates = [t for t in templates if t.category == category]
        return templates
    
    def get_template_for_language(self, language: str) -> List[PromptTemplate]:
        """Get templates for a language"""
        return [t for t in self.templates.values() if t.language == language or not t.language]


class PromptEngineer:
    """Prompt engineering and optimization"""
    
    def __init__(self):
        self.library = PromptLibrary()
    
    def build_prompt(
        self,
        template_id: str,
        complexity: str = "intermediate",
        **variables
    ) -> str:
        """Build prompt from template"""
        template = self.library.get_template(template_id)
        if not template:
            raise ValueError(f"Template not found: {template_id}")
        
        prompt = template.complexity_levels.get(complexity)
        if not prompt:
            prompt = template.complexity_levels.get("intermediate")
        
        # Replace variables
        for var, value in variables.items():
            prompt = prompt.replace(f"{{{var}}}", str(value))
        
        return prompt
    
    def enhance_prompt(
        self,
        prompt: str,
        language: str,
        framework: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Enhance prompt with best practices and context"""
        
        enhanced = prompt
        
        # Add best practices
        templates = self.library.get_template_for_language(language)
        if templates:
            best_practices = templates[0].best_practices
            enhanced += "\\n\\nBest practices to follow:\\n"
            for practice in best_practices:
                enhanced += f"- {practice}\\n"
        
        # Add context
        if context:
            if context.get("existing_code"):
                enhanced += f"\\n\\nExisting code to extend/refactor:\\n{context['existing_code']}\\n"
            
            if context.get("requirements"):
                enhanced += f"\\n\\nRequirements:\\n"
                for req in context["requirements"]:
                    enhanced += f"- {req}\\n"
            
            if context.get("constraints"):
                enhanced += f"\\n\\nConstraints:\\n"
                for constraint in context["constraints"]:
                    enhanced += f"- {constraint}\\n"
        
        return enhanced
    
    def build_chain_of_thought_prompt(self, prompt: str) -> str:
        """Build prompt with chain-of-thought reasoning"""
        return f"""{prompt}

Think step-by-step:
1. Understand the requirements
2. Design the solution
3. Implement the code
4. Add error handling
5. Add documentation
6. Consider edge cases

Then provide:
- Complete, production-ready code
- Detailed explanation
- Testing strategy
- Deployment notes"""
    
    def build_few_shot_prompt(
        self,
        prompt: str,
        examples: List[Tuple[str, str]]
    ) -> str:
        """Build prompt with few-shot examples"""
        
        enriched = prompt
        enriched += "\\n\\nExamples:\\n"
        
        for input_ex, output_ex in examples:
            enriched += f"\\nInput: {input_ex}\\n"
            enriched += f"Output: {output_ex}\\n"
        
        return enriched


# Global instance
_prompt_engineer: Optional[PromptEngineer] = None


def get_prompt_engineer() -> PromptEngineer:
    """Get or create prompt engineer instance"""
    global _prompt_engineer
    if _prompt_engineer is None:
        _prompt_engineer = PromptEngineer()
    return _prompt_engineer
