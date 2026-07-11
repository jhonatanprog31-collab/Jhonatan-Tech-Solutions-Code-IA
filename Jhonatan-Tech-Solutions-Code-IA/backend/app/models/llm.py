# -*- coding: utf-8 -*-
"""
FASE 2 - Models: LLM Integration, Code Generation
"""

from sqlalchemy import Column, String, DateTime, Boolean, Integer, Enum, Text, ForeignKey, Float
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.core.database import Base


class LLMProvider(str, enum.Enum):
    """Available LLM providers"""
    OPENAI = "openai"
    CLAUDE = "claude"
    GEMINI = "gemini"
    DEEPSEEK = "deepseek"
    MISTRAL = "mistral"
    OLLAMA = "ollama"


class CodeLanguage(str, enum.Enum):
    """Supported programming languages"""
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


class ComplexityLevel(str, enum.Enum):
    """Code generation complexity levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class LLMConfig(Base):
    """LLM Provider Configuration"""
    __tablename__ = "llm_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    provider = Column(Enum(LLMProvider), nullable=False, index=True)
    api_key = Column(String(500), nullable=False)
    model_name = Column(String(100))
    
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    
    # Configuration
    max_tokens = Column(Integer, default=2000)
    temperature = Column(Float, default=0.7)
    top_p = Column(Float, default=1.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="llm_configs")
    generation_requests = relationship("CodeGeneration", back_populates="llm_config")
    
    def __repr__(self):
        return f"<LLMConfig {self.provider}>"


class PromptTemplate(Base):
    """Prompt Templates for Code Generation"""
    __tablename__ = "prompt_templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(100))  # backend, frontend, mobile, api, etc
    
    template_text = Column(Text, nullable=False)
    variables = Column(ARRAY(String))  # ['{language}', '{framework}', etc]
    
    language = Column(Enum(CodeLanguage))
    framework = Column(String(100))
    
    is_public = Column(Boolean, default=False)
    is_default = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="prompt_templates")
    
    def __repr__(self):
        return f"<PromptTemplate {self.name}>"


class CodeGeneration(Base):
    """Code Generation Requests & Results"""
    __tablename__ = "code_generations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    llm_config_id = Column(UUID(as_uuid=True), ForeignKey("llm_configs.id"))
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"))
    
    prompt = Column(Text, nullable=False)
    language = Column(Enum(CodeLanguage), nullable=False)
    framework = Column(String(100))
    complexity = Column(Enum(ComplexityLevel), default=ComplexityLevel.INTERMEDIATE)
    
    generated_code = Column(Text)
    is_complete = Column(Boolean, default=False)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    
    tokens_used = Column(Integer)
    error_message = Column(Text)
    
    model_used = Column(String(100))
    generation_time = Column(Float)  # seconds
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="code_generations")
    llm_config = relationship("LLMConfig", back_populates="generation_requests")
    project = relationship("Project", back_populates="code_generations")
    
    def __repr__(self):
        return f"<CodeGeneration {self.language}>"


class CodeAnalysis(Base):
    """Code Analysis Results"""
    __tablename__ = "code_analysis"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    code_generation_id = Column(UUID(as_uuid=True), ForeignKey("code_generations.id", ondelete="CASCADE"))
    
    code = Column(Text, nullable=False)
    language = Column(Enum(CodeLanguage), nullable=False)
    
    # Analysis results
    complexity_score = Column(Float)  # 0-10
    quality_score = Column(Float)  # 0-10
    security_score = Column(Float)  # 0-10
    performance_score = Column(Float)  # 0-10
    
    issues = Column(ARRAY(String))
    suggestions = Column(ARRAY(String))
    best_practices = Column(ARRAY(String))
    
    analysis_data = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="code_analysis")
    
    def __repr__(self):
        return f"<CodeAnalysis {self.language}>"


class ConversationMemory(Base):
    """Persistent conversation memory for context"""
    __tablename__ = "conversation_memory"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String(255), nullable=False, index=True)
    
    messages = Column(JSON, default=[])  # [{role: user/assistant, content: ...}, ...]
    context = Column(JSON, default={})
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="conversation_memory")
    
    def __repr__(self):
        return f"<ConversationMemory {self.session_id}>"
