# -*- coding: utf-8 -*-
"""
FASE 3 - IDE Online Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User

router = APIRouter(prefix="/api/v1/ide", tags=["IDE"])


@router.post("/editor/files/create")
async def create_file(
    path: str,
    content: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create file in IDE (FASE 3)"""
    return {"message": "File creation (FASE 3)", "status": "not_implemented"}


@router.get("/editor/files")
async def list_files(current_user: User = Depends(get_current_user)):
    """List files (FASE 3)"""
    return {"message": "File listing (FASE 3)", "status": "not_implemented"}


@router.post("/terminal/execute")
async def execute_command(
    command: str,
    current_user: User = Depends(get_current_user)
):
    """Execute terminal command (FASE 3)"""
    return {"message": "Terminal execution (FASE 3)", "status": "not_implemented"}
