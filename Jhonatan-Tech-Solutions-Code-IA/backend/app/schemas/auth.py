# -*- coding: utf-8 -*-
"""
FASE 1 - Schemas: Authentication & Validation
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    DEVELOPER = "developer"
    MANAGER = "manager"
    VIEWER = "viewer"


# ===================== Registration =====================

class UserRegister(BaseModel):
    """User registration request"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)
    
    @validator('username')
    def username_alphanumeric(cls, v):
        assert v.isalnum(), 'Username must be alphanumeric'
        return v
    
    @validator('password')
    def password_strength(cls, v):
        has_upper = any(c.isupper() for c in v)
        has_lower = any(c.islower() for c in v)
        has_digit = any(c.isdigit() for c in v)
        has_special = any(c in '!@#$%^&*' for c in v)
        
        if not (has_upper and has_lower and has_digit and has_special):
            raise ValueError('Password must contain uppercase, lowercase, digit, and special character')
        return v


class UserLogin(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response"""
    id: str
    email: str
    username: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


# ===================== Token =====================

class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class TokenRefresh(BaseModel):
    """Token refresh request"""
    refresh_token: str


# ===================== Password Recovery =====================

class ForgotPassword(BaseModel):
    """Forgot password request"""
    email: EmailStr


class ResetPassword(BaseModel):
    """Reset password request"""
    token: str
    password: str = Field(..., min_length=8, max_length=100)
    password_confirm: str


class ChangePassword(BaseModel):
    """Change password request (authenticated)"""
    old_password: str
    new_password: str = Field(..., min_length=8)
    new_password_confirm: str


# ===================== Email Verification =====================

class VerifyEmail(BaseModel):
    """Email verification request"""
    token: str


class ResendVerificationEmail(BaseModel):
    """Resend verification email"""
    email: EmailStr


# ===================== MFA =====================

class EnableMFA(BaseModel):
    """Enable MFA request"""
    password: str


class VerifyMFA(BaseModel):
    """Verify MFA request"""
    code: str
    password: str


class MFAResponse(BaseModel):
    """MFA response"""
    secret: str
    qr_code: str
    backup_codes: List[str]


# ===================== Profile =====================

class UpdateProfile(BaseModel):
    """Update profile request"""
    full_name: Optional[str] = Field(None, max_length=255)
    preferences: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None


class UpdateAvatar(BaseModel):
    """Update avatar request"""
    avatar_url: str


# ===================== Sessions =====================

class SessionResponse(BaseModel):
    """Session response"""
    id: str
    device_name: Optional[str]
    ip_address: str
    user_agent: str
    last_activity: datetime
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class RevokeSession(BaseModel):
    """Revoke session request"""
    session_id: str


# ===================== Audit Logs =====================

class AuditLogResponse(BaseModel):
    """Audit log response"""
    id: str
    user_id: Optional[str]
    action: str
    entity_type: str
    entity_id: str
    ip_address: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
