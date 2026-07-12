# -*- coding: utf-8 -*-
"""
FASE 1 - Models: User, Authentication & Security
"""

from sqlalchemy import Column, String, DateTime, Boolean, Integer, Enum, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.core.database import Base


class UserRole(str, enum.Enum):
    """User roles for RBAC"""
    ADMIN = "admin"
    USER = "user"
    DEVELOPER = "developer"
    MANAGER = "manager"
    VIEWER = "viewer"


class User(Base):
    """User model with extended fields"""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    avatar_url = Column(String(500))
    
    # Status & Verification
    is_active = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    email_verified_at = Column(DateTime(timezone=True))
    
    # MFA
    mfa_enabled = Column(Boolean, default=False)
    mfa_secret = Column(String(32))
    
    # Role-based access control
    role = Column(Enum(UserRole), default=UserRole.USER)
    permissions = Column(ARRAY(String), default=[])
    
    # Settings
    preferences = Column(JSON, default={})
    settings = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    llm_configs = relationship("LLMConfig", back_populates="user", cascade="all, delete-orphan")
    code_generations = relationship("CodeGeneration", back_populates="user", cascade="all, delete-orphan")
    code_analysis = relationship("CodeAnalysis", back_populates="user", cascade="all, delete-orphan")
    conversation_memory = relationship("ConversationMemory", back_populates="user", cascade="all, delete-orphan")
    prompt_templates = relationship("PromptTemplate", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"


class Session(Base):
    """User sessions for session management"""
    __tablename__ = "sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = Column(String(500), unique=True, index=True)
    refresh_token = Column(String(500), unique=True, index=True)
    
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    device_name = Column(String(100))
    
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session {self.user_id}>"


class AuditLog(Base):
    """Audit logging for security"""
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    action = Column(String(100), index=True)
    entity_type = Column(String(100))
    entity_id = Column(String(100))
    
    old_values = Column(JSON)
    new_values = Column(JSON)
    
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    
    status = Column(String(50))  # success, failed
    error_message = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog {self.action}>"


class PasswordReset(Base):
    """Password reset tokens"""
    __tablename__ = "password_resets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), index=True)
    token = Column(String(255), unique=True, index=True)
    
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    def __repr__(self):
        return f"<PasswordReset {self.email}>"


class EmailVerification(Base):
    """Email verification tokens"""
    __tablename__ = "email_verifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), index=True)
    token = Column(String(255), unique=True, index=True)
    
    is_verified = Column(Boolean, default=False)
    verified_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    def __repr__(self):
        return f"<EmailVerification {self.email}>"


class RateLimitLog(Base):
    """Rate limiting logs"""
    __tablename__ = "rate_limit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    ip_address = Column(String(45), index=True)
    endpoint = Column(String(255))
    
    request_count = Column(Integer, default=1)
    is_blocked = Column(Boolean, default=False)
    
    window_start = Column(DateTime(timezone=True), server_default=func.now())
    window_end = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<RateLimitLog {self.ip_address}>"
