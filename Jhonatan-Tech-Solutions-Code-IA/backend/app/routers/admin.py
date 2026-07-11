# -*- coding: utf-8 -*-
"""
Admin Routes - For system administration
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User, UserRole
from app.models.user_auth import AuditLog

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


def verify_admin(current_user: User = Depends(get_current_user)) -> User:
    """Verify admin role"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@router.get("/users")
async def list_users(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """List all users (Admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return {"users": users, "total": len(users)}


@router.get("/audit-logs")
async def get_audit_logs(
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """Get audit logs (Admin only)"""
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
    return {"logs": logs, "total": len(logs)}


@router.post("/users/{user_id}/disable")
async def disable_user(
    user_id: str,
    admin: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Disable user (Admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = False
    db.commit()
    
    return {"message": f"User {user.email} disabled"}
