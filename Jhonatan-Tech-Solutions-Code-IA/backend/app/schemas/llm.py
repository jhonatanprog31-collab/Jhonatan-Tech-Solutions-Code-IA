# -*- coding: utf-8 -*-
"""
FASE 2 - Schemas: LLM & Code Generation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class LLMProvider(str, Enum):
    OPENAI = "openai"
    CLAUDE = "claude"
    GEMINI = "gemini"
    DEEPSEEK = "deepseek"
    MISTRAL = "mistral"
    OLLAMA = "ollama"


class CodeLanguage(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    GO = "go"
    JAVA = "java"
    CSHARP = "csharp"
    RUST = "rust"
    PHP = "php"
    KOTLIN = "kotlin"
    SWIFT = "swift"


# ===================== LLM Config =====================

class LLMConfigCreate(BaseModel):
    """Create LLM configuration"""
    provider: LLMProvider
    api_key: str
    model_name: str
    max_tokens: Optional[int] = 2000
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 1.0


class LLMConfigResponse(BaseModel):
    """LLM configuration response"""
    id: str
    provider: LLMProvider
    model_name: str
    is_active: bool
    is_default: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== Prompt Templates =====================

class PromptTemplateCreate(BaseModel):
    """Create prompt template"""
    name: str
    description: Optional[str]
    template_text: str
    variables: List[str]
    language: Optional[CodeLanguage]
    framework: Optional[str]
    is_public: bool = False


class PromptTemplateResponse(BaseModel):
    """Prompt template response"""
    id: str
    name: str
    category: str
    language: Optional[CodeLanguage]
    framework: Optional[str]
    is_public: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== Code Generation =====================

class CodeGenerationRequest(BaseModel):
    """Code generation request"""
    prompt: str = Field(..., min_length=5, max_length=5000)
    language: CodeLanguage
    framework: Optional[str] = None
    complexity: str = "intermediate"
    llm_provider: Optional[LLMProvider] = None
    project_id: Optional[str] = None


class CodeGenerationResponse(BaseModel):
    """Code generation response"""
    id: str
    prompt: str
    language: CodeLanguage
    framework: Optional[str]
    complexity: str
    generated_code: Optional[str]
    status: str
    model_used: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== Code Analysis =====================

class CodeAnalysisRequest(BaseModel):
    """Code analysis request"""
    code: str
    language: CodeLanguage


class CodeAnalysisResponse(BaseModel):
    """Code analysis response"""
    language: CodeLanguage
    complexity_score: Optional[float]
    quality_score: Optional[float]
    security_score: Optional[float]
    performance_score: Optional[float]
    issues: List[str]
    suggestions: List[str]
    best_practices: List[str]
    
    class Config:
        from_attributes = True


# ===================== Conversation =====================

class MessageRequest(BaseModel):
    """Chat message"""
    role: str  # user, assistant
    content: str


class ConversationResponse(BaseModel):
    """Conversation response"""
    session_id: str
    messages: List[Dict[str, Any]]
    context: Dict[str, Any]
    
    class Config:
        from_attributes = True
