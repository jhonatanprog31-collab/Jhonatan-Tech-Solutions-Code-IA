# -*- coding: utf-8 -*-
"""
FASE 1 - Authentication Routes (Complete)
"""

from fastapi import APIRouter, HTTPException, Depends, status, Header, Request
from sqlalchemy.orm import Session
from typing import Optional, List
import logging

from app.core.database import get_db
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    TokenRefresh,
    ForgotPassword,
    ResetPassword,
    ChangePassword,
    VerifyEmail,
    ResendVerificationEmail,
    EnableMFA,
    VerifyMFA,
    MFAResponse,
    UpdateProfile,
    UserResponse,
    SessionResponse,
)
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.models.user_auth import User, Session as SessionModel
from app.core.security import decode_access_token
from app.schemas.auth import AuditLogResponse
from app.models.user_auth import AuditLog
import pyotp
import asyncio

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError()
        
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return user
    except:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


# ===================== Registration =====================

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: UserRegister,
    db: Session = Depends(get_db),
    req: Request = None
):
    """Register new user"""
    try:
        user = AuthService.register_user(db, request)
        
        # Create and send verification email
        token = AuthService.create_verification_email(db, user.email)
        
        try:
            email_service = EmailService(provider="sendgrid")
            asyncio.create_task(
                email_service.send_verification_email(
                    email=user.email,
                    verification_token=token
                )
            )
            logger.info(f"Verification email sent to {user.email}")
        except Exception as e:
            logger.error(f"Failed to send verification email: {str(e)}")
        
        # Audit log
        audit = AuditLog(
            user_id=None,
            action="user_registered",
            entity_type="user",
            entity_id=str(user.id),
            ip_address=req.client.host if req else None,
            status="success"
        )
        db.add(audit)
        db.commit()
        
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


# ===================== Login =====================

@router.post("/login", response_model=TokenResponse)
async def login(
    request: UserLogin,
    db: Session = Depends(get_db),
    req: Request = None
):
    """Login user"""
    try:
        user, access_token, refresh_token = AuthService.login_user(
            db=db,
            email=request.email,
            password=request.password,
            ip_address=req.client.host if req else None,
            user_agent=req.headers.get("user-agent") if req else None,
        )
        
        # Audit log
        audit = AuditLog(
            user_id=user.id,
            action="user_login",
            entity_type="user",
            entity_id=str(user.id),
            ip_address=req.client.host if req else None,
            status="success"
        )
        db.add(audit)
        db.commit()
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 3600,
            "user": user
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


# ===================== Logout =====================

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    req: Request = None
):
    """Logout user"""
    try:
        session = db.query(SessionModel).filter(
            SessionModel.user_id == current_user.id
        ).first()
        
        if session:
            AuthService.logout_user(db, session.id)
        
        # Audit log
        audit = AuditLog(
            user_id=current_user.id,
            action="user_logout",
            entity_type="user",
            entity_id=str(current_user.id),
            ip_address=req.client.host if req else None,
            status="success"
        )
        db.add(audit)
        db.commit()
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")


# ===================== Token Refresh =====================

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: TokenRefresh,
    db: Session = Depends(get_db)
):
    """Refresh access token"""
    try:
        new_access_token = AuthService.refresh_token(db, request.refresh_token)
        
        session = db.query(SessionModel).filter(
            SessionModel.refresh_token == request.refresh_token
        ).first()
        
        return {
            "access_token": new_access_token,
            "refresh_token": request.refresh_token,
            "token_type": "bearer",
            "expires_in": 3600,
            "user": session.user
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


# ===================== Email Verification =====================

@router.post("/verify-email", status_code=status.HTTP_200_OK)
async def verify_email(
    request: VerifyEmail,
    db: Session = Depends(get_db)
):
    """Verify user email"""
    try:
        AuthService.verify_email(db, request.token)
        return {"message": "Email verified successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/resend-verification")
async def resend_verification(
    request: ResendVerificationEmail,
    db: Session = Depends(get_db)
):
    """Resend verification email"""
    try:
        token = AuthService.create_verification_email(db, request.email)
        
        email_service = EmailService(provider="sendgrid")
        asyncio.create_task(
            email_service.send_verification_email(
                email=request.email,
                verification_token=token
            )
        )
        
        return {"message": "Verification email sent"}
    except Exception as e:
        logger.error(f"Resend verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send email"
        )


# ===================== Password Recovery =====================

@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPassword,
    db: Session = Depends(get_db)
):
    """Request password reset"""
    try:
        token = AuthService.create_password_reset(db, request.email)
        if token:
            email_service = EmailService(provider="sendgrid")
            asyncio.create_task(
                email_service.send_password_reset_email(
                    email=request.email,
                    reset_token=token
                )
            )
            logger.info(f"Password reset email sent to {request.email}")
        return {"message": "If email exists, password reset link will be sent"}
    except Exception as e:
        logger.error(f"Forgot password error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process request"
        )


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    request: ResetPassword,
    db: Session = Depends(get_db)
):
    """Reset password"""
    if request.password != request.password_confirm:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    try:
        AuthService.reset_password(db, request.token, request.password)
        return {"message": "Password reset successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ===================== Profile =====================

@router.get("/me", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return current_user


@router.put("/profile")
async def update_profile(
    request: UpdateProfile,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile"""
    if request.full_name:
        current_user.full_name = request.full_name
    if request.preferences:
        current_user.preferences = request.preferences
    if request.settings:
        current_user.settings = request.settings
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


# ===================== MFA =====================

@router.post("/mfa/enable", response_model=MFAResponse)
async def enable_mfa(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enable MFA for user"""
    try:
        secret, qr_code, backup_codes = AuthService.enable_mfa(current_user)
        
        current_user.mfa_secret = secret
        db.commit()
        
        return {
            "secret": secret,
            "qr_code": qr_code,
            "backup_codes": backup_codes
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to enable MFA"
        )


@router.post("/mfa/verify", status_code=status.HTTP_200_OK)
async def verify_mfa(
    request: VerifyMFA,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify and enable MFA"""
    try:
        if not AuthService.verify_mfa(current_user.mfa_secret, request.code):
            raise ValueError("Invalid MFA code")
        
        current_user.mfa_enabled = True
        db.commit()
        
        return {"message": "MFA enabled successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ===================== Sessions =====================

@router.get("/sessions", response_model=List[SessionResponse])
async def get_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user sessions"""
    sessions = db.query(SessionModel).filter(
        SessionModel.user_id == current_user.id,
        SessionModel.is_active == True
    ).all()
    return sessions


@router.post("/sessions/revoke")
async def revoke_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Revoke specific session"""
    session = db.query(SessionModel).filter(
        SessionModel.id == session_id,
        SessionModel.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.is_active = False
    db.commit()
    
    return {"message": "Session revoked"}


@router.post("/sessions/revoke-all")
async def revoke_all_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Revoke all sessions"""
    sessions = db.query(SessionModel).filter(
        SessionModel.user_id == current_user.id
    ).all()
    
    for session in sessions:
        session.is_active = False
    
    db.commit()
    
    return {"message": "All sessions revoked"}
