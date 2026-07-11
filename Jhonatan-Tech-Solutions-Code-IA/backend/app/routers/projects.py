# -*- coding: utf-8 -*-
"""
FASE 8 - Projects & Tasks Management
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User

router = APIRouter(prefix="/api/v1/projects", tags=["Projects"])


@router.post("/create")
async def create_project(
    name: str,
    description: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create project (FASE 8)"""
    return {"message": "Project creation (FASE 8)", "status": "not_implemented"}


@router.get("/")
async def list_projects(current_user: User = Depends(get_current_user)):
    """List user projects (FASE 8)"""
    return {"message": "Project listing (FASE 8)", "status": "not_implemented"}


@router.post("/tasks/create")
async def create_task(
    project_id: str,
    title: str,
    current_user: User = Depends(get_current_user)
):
    """Create task (FASE 8)"""
    return {"message": "Task creation (FASE 8)", "status": "not_implemented"}
