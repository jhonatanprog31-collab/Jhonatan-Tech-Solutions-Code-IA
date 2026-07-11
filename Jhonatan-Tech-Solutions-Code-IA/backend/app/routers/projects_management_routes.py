# -*- coding: utf-8 -*-
"""
FASE 8 - Project Management Routes
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import logging

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Task, Sprint, TaskStatus, Project
from uuid import uuid4

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/projects", tags=["Project Management"])


# ===================== Tasks =====================

@router.post("/{project_id}/tasks")
async def create_task(
    project_id: str,
    title: str,
    description: Optional[str] = None,
    priority: int = 0,
    assigned_to: Optional[str] = None,
    due_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create task in project"""
    try:
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == current_user.id
        ).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        task = Task(
            id=uuid4(),
            project_id=project.id,
            user_id=current_user.id,
            title=title,
            description=description,
            priority=priority,
            assigned_to=assigned_to,
            due_date=due_date,
            status=TaskStatus.TODO
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        return {
            "id": str(task.id),
            "title": task.title,
            "status": task.status.value,
            "priority": task.priority,
            "created_at": task.created_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create task")


@router.get("/{project_id}/tasks")
async def list_tasks(
    project_id: str,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """List project tasks"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    query = db.query(Task).filter(Task.project_id == project.id)
    
    if status:
        query = query.filter(Task.status == status)
    
    tasks = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(t.id),
            "title": t.title,
            "status": t.status.value,
            "priority": t.priority,
            "due_date": t.due_date
        }
        for t in tasks
    ]


@router.put("/tasks/{task_id}")
async def update_task(
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Verify permission
    project = db.query(Project).filter(
        Project.id == task.project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=403, detail="No permission")
    
    if title:
        task.title = title
    if description:
        task.description = description
    if status:
        task.status = TaskStatus(status)
    if priority is not None:
        task.priority = priority
    
    task.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Task updated"}


@router.delete("/tasks/{task_id}")
async def delete_task(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    project = db.query(Project).filter(
        Project.id == task.project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=403, detail="No permission")
    
    db.delete(task)
    db.commit()
    
    return {"message": "Task deleted"}


# ===================== Sprints =====================

@router.post("/{project_id}/sprints")
async def create_sprint(
    project_id: str,
    name: str,
    description: Optional[str] = None,
    start_date: datetime = None,
    end_date: datetime = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create sprint"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    sprint = Sprint(
        id=uuid4(),
        project_id=project.id,
        name=name,
        description=description,
        start_date=start_date,
        end_date=end_date
    )
    
    db.add(sprint)
    db.commit()
    
    return {
        "id": str(sprint.id),
        "name": sprint.name,
        "status": "active",
        "created_at": sprint.created_at
    }


@router.get("/{project_id}/sprints")
async def list_sprints(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List project sprints"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    sprints = db.query(Sprint).filter(Sprint.project_id == project.id).all()
    
    return [
        {
            "id": str(s.id),
            "name": s.name,
            "start_date": s.start_date,
            "end_date": s.end_date
        }
        for s in sprints
    ]


# ===================== Kanban Board =====================

@router.get("/{project_id}/board")
async def get_kanban_board(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get Kanban board view"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get tasks grouped by status
    tasks_by_status = {}
    
    for status in [TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.IN_REVIEW, TaskStatus.DONE]:
        tasks = db.query(Task).filter(
            Task.project_id == project.id,
            Task.status == status
        ).all()
        
        tasks_by_status[status.value] = [
            {
                "id": str(t.id),
                "title": t.title,
                "priority": t.priority
            }
            for t in tasks
        ]
    
    return tasks_by_status
