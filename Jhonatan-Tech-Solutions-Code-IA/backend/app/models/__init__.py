# -*- coding: utf-8 -*-
"""
Models package - Import all models to ensure relationships are registered
"""

# Import models in correct order to avoid circular imports
from app.models.user_auth import User, Session, AuditLog, PasswordReset, EmailVerification, RateLimitLog
from app.models.llm import LLMConfig, PromptTemplate, CodeGeneration, CodeAnalysis, ConversationMemory, LLMProvider, CodeLanguage, ComplexityLevel
from app.models.phases import Project, ProjectFile, Container, DeploymentConfig, Documentation, Task, Sprint, Template, Plugin, Organization, Subscription, Payment, Metrics, Alert, TaskStatus, FileType

__all__ = [
    # Auth models
    "User",
    "Session",
    "AuditLog",
    "PasswordReset",
    "EmailVerification",
    "RateLimitLog",
    # LLM models
    "LLMConfig",
    "PromptTemplate",
    "CodeGeneration",
    "CodeAnalysis",
    "ConversationMemory",
    # Project models
    "Project",
    "ProjectFile",
    "Container",
    "DeploymentConfig",
    "Documentation",
    "Task",
    "Sprint",
    "Template",
    "Plugin",
    "Organization",
    "Subscription",
    "Payment",
    "Metrics",
    "Alert",
    # Enums
    "LLMProvider",
    "CodeLanguage",
    "ComplexityLevel",
    "TaskStatus",
    "FileType",
]
