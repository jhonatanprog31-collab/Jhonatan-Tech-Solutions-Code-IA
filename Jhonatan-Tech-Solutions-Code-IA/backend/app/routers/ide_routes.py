# -*- coding: utf-8 -*-
"""
FASE 3 - IDE Routes
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import Optional, List
import logging

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Project, ProjectFile, FileType
from uuid import uuid4
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/ide", tags=["IDE"])


# ===================== Projects =====================

@router.post("/projects")
async def create_project(
    name: str,
    description: Optional[str] = None,
    language: str = "python",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new project"""
    try:
        project = Project(
            id=uuid4(),
            user_id=current_user.id,
            name=name,
            description=description,
            language=language
        )
        
        db.add(project)
        db.commit()
        db.refresh(project)
        
        return {
            "id": str(project.id),
            "name": project.name,
            "language": project.language,
            "created_at": project.created_at
        }
    except Exception as e:
        logger.error(f"Project creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create project")


@router.get("/projects")
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """List user's projects"""
    projects = db.query(Project).filter(
        Project.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "language": p.language,
            "created_at": p.created_at
        }
        for p in projects
    ]


@router.get("/projects/{project_id}")
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project details"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {
        "id": str(project.id),
        "name": project.name,
        "description": project.description,
        "language": project.language,
        "created_at": project.created_at
    }


# ===================== Files =====================

@router.post("/projects/{project_id}/files")
async def create_file(
    project_id: str,
    path: str,
    name: str,
    content: str = "",
    file_type: FileType = FileType.OTHER,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create file in project"""
    try:
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == current_user.id
        ).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        file = ProjectFile(
            id=uuid4(),
            project_id=project.id,
            path=path,
            name=name,
            file_type=file_type,
            content=content,
            size=len(content)
        )
        
        db.add(file)
        db.commit()
        
        return {
            "id": str(file.id),
            "path": file.path,
            "name": file.name,
            "created_at": file.created_at
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create file")


@router.get("/projects/{project_id}/files")
async def list_files(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List files in project"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    files = db.query(ProjectFile).filter(
        ProjectFile.project_id == project.id
    ).all()
    
    return [
        {
            "id": str(f.id),
            "path": f.path,
            "name": f.name,
            "type": f.file_type.value if f.file_type else "other",
            "size": f.size
        }
        for f in files
    ]


@router.get("/projects/{project_id}/files/{file_id}")
async def get_file(
    project_id: str,
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get file content"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = db.query(ProjectFile).filter(
        ProjectFile.id == file_id,
        ProjectFile.project_id == project.id
    ).first()
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "id": str(file.id),
        "path": file.path,
        "name": file.name,
        "content": file.content,
        "type": file.file_type.value if file.file_type else "other"
    }


@router.put("/projects/{project_id}/files/{file_id}")
async def update_file(
    project_id: str,
    file_id: str,
    content: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update file content"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = db.query(ProjectFile).filter(
        ProjectFile.id == file_id,
        ProjectFile.project_id == project.id
    ).first()
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    file.content = content
    file.size = len(content)
    file.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "File updated"}


@router.delete("/projects/{project_id}/files/{file_id}")
async def delete_file(
    project_id: str,
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete file"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = db.query(ProjectFile).filter(
        ProjectFile.id == file_id,
        ProjectFile.project_id == project.id
    ).first()
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    db.delete(file)
    db.commit()
    
    return {"message": "File deleted"}


# ===================== Terminal =====================

@router.post("/projects/{project_id}/terminal/execute")
async def execute_terminal_command(
    project_id: str,
    command: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Execute terminal command in project context"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # TODO: Implement actual terminal execution with sandbox
    return {
        "command": command,
        "output": "Terminal execution would run here (FASE 4)",
        "status": "not_implemented"
    }
