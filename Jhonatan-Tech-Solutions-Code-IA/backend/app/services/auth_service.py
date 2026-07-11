# -*- coding: utf-8 -*-
"""
FASE 1 - Authentication Services
"""

import secrets
import pyotp
from datetime import datetime, timedelta
from typing import Optional, Tuple, List
import logging
from sqlalchemy.orm import Session
from uuid import uuid4

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.models.user_auth import (
    User,
    Session as SessionModel,
    PasswordReset,
    EmailVerification,
)
from app.schemas.auth import UserRegister, UserLogin
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AuthService:
    """Authentication service"""
    
    @staticmethod
    def register_user(db: Session, user_data: UserRegister) -> User:
        """Register new user"""
        # Check if user exists
        existing = db.query(User).filter(
            (User.email == user_data.email) | (User.username == user_data.username)
        ).first()
        
        if existing:
            raise ValueError("User already exists")
        
        # Create user
        user = User(
            id=uuid4(),
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=get_password_hash(user_data.password),
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"User registered: {user.email}")
        return user
    
    @staticmethod
    def login_user(
        db: Session,
        email: str,
        password: str,
        ip_address: str,
        user_agent: str,
    ) -> Tuple[User, str, str]:
        """Login user and create session"""
        # Find user
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid credentials")
        
        if not user.is_active:
            raise ValueError("User is not active")
        
        if not user.is_verified:
            raise ValueError("User email is not verified")
        
        # Create tokens
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email},
            expires_delta=timedelta(hours=1)
        )
        refresh_token = secrets.token_urlsafe(32)
        
        # Create session
        session = SessionModel(
            id=uuid4(),
            user_id=user.id,
            token=access_token,
            refresh_token=refresh_token,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        
        user.last_login = datetime.utcnow()
        
        db.add(session)
        db.commit()
        
        logger.info(f"User logged in: {user.email}")
        return user, access_token, refresh_token
    
    @staticmethod
    def refresh_token(db: Session, refresh_token: str) -> str:
        """Refresh access token"""
        session = db.query(SessionModel).filter(
            SessionModel.refresh_token == refresh_token
        ).first()
        
        if not session or not session.is_active:
            raise ValueError("Invalid refresh token")
        
        if session.expires_at < datetime.utcnow():
            raise ValueError("Refresh token expired")
        
        user = session.user
        new_access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email},
            expires_delta=timedelta(hours=1)
        )
        
        session.token = new_access_token
        db.commit()
        
        return new_access_token
    
    @staticmethod
    def logout_user(db: Session, session_id: str) -> None:
        """Logout user"""
        session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
        if session:
            session.is_active = False
            db.commit()
            logger.info(f"User logged out: {session.user.email}")
    
    @staticmethod
    def enable_mfa(user: User) -> Tuple[str, str, List[str]]:
        """Enable MFA for user"""
        secret = pyotp.random_base32()
        totp = pyotp.TOTP(secret)
        qr_code = totp.provisioning_uri(
            name=user.email,
            issuer_name='Jhonatan Tech Solutions IA'
        )
        
        backup_codes = [secrets.token_urlsafe(8) for _ in range(10)]
        
        return secret, qr_code, backup_codes
    
    @staticmethod
    def verify_mfa(secret: str, code: str) -> bool:
        """Verify MFA code"""
        totp = pyotp.TOTP(secret)
        return totp.verify(code)
    
    @staticmethod
    def create_password_reset(db: Session, email: str) -> str:
        """Create password reset token"""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        
        token = secrets.token_urlsafe(32)
        reset = PasswordReset(
            id=uuid4(),
            email=email,
            token=token,
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )
        
        db.add(reset)
        db.commit()
        
        return token
    
    @staticmethod
    def reset_password(db: Session, token: str, new_password: str) -> bool:
        """Reset password with token"""
        reset = db.query(PasswordReset).filter(
            PasswordReset.token == token
        ).first()
        
        if not reset or reset.is_used:
            raise ValueError("Invalid reset token")
        
        if reset.expires_at < datetime.utcnow():
            raise ValueError("Reset token expired")
        
        user = db.query(User).filter(User.email == reset.email).first()
        if not user:
            raise ValueError("User not found")
        
        user.hashed_password = get_password_hash(new_password)
        reset.is_used = True
        reset.used_at = datetime.utcnow()
        
        db.commit()
        logger.info(f"Password reset: {user.email}")
        return True
    
    @staticmethod
    def create_verification_email(db: Session, email: str) -> str:
        """Create email verification token"""
        token = secrets.token_urlsafe(32)
        verification = EmailVerification(
            id=uuid4(),
            email=email,
            token=token,
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        
        db.add(verification)
        db.commit()
        
        return token
    
    @staticmethod
    def verify_email(db: Session, token: str) -> bool:
        """Verify email with token"""
        verification = db.query(EmailVerification).filter(
            EmailVerification.token == token
        ).first()
        
        if not verification or verification.is_verified:
            raise ValueError("Invalid verification token")
        
        if verification.expires_at < datetime.utcnow():
            raise ValueError("Verification token expired")
        
        user = db.query(User).filter(User.email == verification.email).first()
        if not user:
            raise ValueError("User not found")
        
        user.is_verified = True
        user.is_active = True
        user.email_verified_at = datetime.utcnow()
        
        verification.is_verified = True
        verification.verified_at = datetime.utcnow()
        
        db.commit()
        logger.info(f"Email verified: {user.email}")
        return True
