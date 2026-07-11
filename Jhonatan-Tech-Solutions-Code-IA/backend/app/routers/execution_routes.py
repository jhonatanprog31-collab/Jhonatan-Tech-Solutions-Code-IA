# -*- coding: utf-8 -*-
"""
FASE 4 - Environment Execution Routes
"""

from fastapi import APIRouter, HTTPException, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
import logging
import docker
from docker.errors import ImageNotFound

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Container, Project
from uuid import uuid4

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/execution", tags=["Execution"])

# Docker client
try:
    docker_client = docker.from_env()
except Exception as e:
    logger.warning(f"Docker not available: {str(e)}")
    docker_client = None


# ===================== Container Management =====================

@router.post("/containers/create")
async def create_container(
    project_id: str,
    dockerfile_content: str,
    cpu_limit: float = 1.0,
    memory_limit: float = 512.0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create and start container for project"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == current_user.id
        ).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Build image
        image_name = f"jts-{project_id[:8]}"
        tag = f"{image_name}:latest"
        
        image, build_logs = docker_client.images.build(
            fileobj=dockerfile_content.encode(),
            tag=tag,
            rm=True
        )
        
        # Create container
        container = docker_client.containers.create(
            tag,
            name=f"container-{uuid4()}",
            cpu_quota=int(cpu_limit * 100000),
            mem_limit=f"{int(memory_limit)}m",
            detach=True,
            stdin_open=True,
            tty=True
        )
        
        # Start container
        container.start()
        
        # Store in DB
        db_container = Container(
            id=uuid4(),
            project_id=project.id,
            container_id=container.id,
            image_name=tag,
            status="running",
            cpu_limit=cpu_limit,
            memory_limit=memory_limit
        )
        
        db.add(db_container)
        db.commit()
        
        logger.info(f"Container created: {container.id}")
        
        return {
            "id": str(db_container.id),
            "container_id": container.id[:12],
            "status": "running",
            "created_at": db_container.created_at
        }
        
    except Exception as e:
        logger.error(f"Container creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/containers/{container_id}")
async def get_container_status(
    container_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get container status"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        container = docker_client.containers.get(container_id)
        
        return {
            "id": container.id[:12],
            "status": container.status,
            "stats": container.stats(stream=False)
        }
        
    except Exception as e:
        logger.error(f"Container status error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get container status")


@router.post("/containers/{container_id}/execute")
async def execute_in_container(
    container_id: str,
    command: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Execute command in container"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        container = docker_client.containers.get(container_id)
        
        exit_code, output = container.exec_run(command)
        
        return {
            "command": command,
            "exit_code": exit_code,
            "output": output.decode('utf-8') if output else ""
        }
        
    except Exception as e:
        logger.error(f"Container execution error: {str(e)}")
        raise HTTPException(status_code=500, detail="Command execution failed")


@router.post("/containers/{container_id}/stop")
async def stop_container(
    container_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop container"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        container = docker_client.containers.get(container_id)
        container.stop(timeout=10)
        
        # Update DB
        db_container = db.query(Container).filter(
            Container.container_id == container_id
        ).first()
        
        if db_container:
            db_container.status = "stopped"
            db.commit()
        
        return {"message": "Container stopped"}
        
    except Exception as e:
        logger.error(f"Container stop error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to stop container")


@router.get("/containers/{container_id}/logs")
async def get_container_logs(
    container_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get container logs"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        container = docker_client.containers.get(container_id)
        logs = container.logs(stdout=True, stderr=True).decode('utf-8')
        
        return {
            "container_id": container_id[:12],
            "logs": logs
        }
        
    except Exception as e:
        logger.error(f"Container logs error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get logs")


# ===================== Sandbox Limits =====================

@router.post("/containers/{container_id}/limits")
async def set_resource_limits(
    container_id: str,
    cpu_limit: float,
    memory_limit: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Set resource limits for container"""
    try:
        if not docker_client:
            raise HTTPException(status_code=503, detail="Docker not available")
        
        container = docker_client.containers.get(container_id)
        
        container.update(
            cpu_quota=int(cpu_limit * 100000),
            mem_limit=f"{int(memory_limit)}m"
        )
        
        return {"message": "Limits updated"}
        
    except Exception as e:
        logger.error(f"Limits update error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update limits")
