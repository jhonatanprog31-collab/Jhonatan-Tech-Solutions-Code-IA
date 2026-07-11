# -*- coding: utf-8 -*-
"""
FASE 12 - Monitoring & Analytics Routes
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import Optional
import logging
from datetime import datetime, timedelta

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Metrics, Alert, Project
from uuid import uuid4

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/monitoring", tags=["Monitoring"])


# ===================== Metrics =====================

@router.get("/projects/{project_id}/metrics")
async def get_project_metrics(
    project_id: str,
    time_range: str = "24h",  # 1h, 24h, 7d, 30d
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project metrics"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Calculate time range
    time_delta = {
        "1h": timedelta(hours=1),
        "24h": timedelta(hours=24),
        "7d": timedelta(days=7),
        "30d": timedelta(days=30)
    }.get(time_range, timedelta(hours=24))
    
    start_time = datetime.utcnow() - time_delta
    
    metrics = db.query(Metrics).filter(
        Metrics.project_id == project.id,
        Metrics.timestamp >= start_time
    ).all()
    
    if not metrics:
        return {
            "project_id": project_id,
            "cpu_avg": 0,
            "memory_avg": 0,
            "disk_avg": 0,
            "requests_total": 0,
            "errors_total": 0,
            "avg_response_time": 0
        }
    
    # Calculate aggregates
    cpu_usage = [m.cpu_usage for m in metrics if m.cpu_usage]
    memory_usage = [m.memory_usage for m in metrics if m.memory_usage]
    disk_usage = [m.disk_usage for m in metrics if m.disk_usage]
    
    return {
        "project_id": project_id,
        "time_range": time_range,
        "cpu_avg": sum(cpu_usage) / len(cpu_usage) if cpu_usage else 0,
        "memory_avg": sum(memory_usage) / len(memory_usage) if memory_usage else 0,
        "disk_avg": sum(disk_usage) / len(disk_usage) if disk_usage else 0,
        "requests_total": sum(m.request_count for m in metrics),
        "errors_total": sum(m.error_count for m in metrics),
        "avg_response_time": sum(m.response_time for m in metrics if m.response_time) / len([m for m in metrics if m.response_time]) if any(m.response_time for m in metrics) else 0,
        "metrics_count": len(metrics)
    }


@router.post("/projects/{project_id}/metrics")
async def record_metrics(
    project_id: str,
    cpu_usage: float = 0,
    memory_usage: float = 0,
    disk_usage: float = 0,
    request_count: int = 0,
    error_count: int = 0,
    response_time: float = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record project metrics"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        metric = Metrics(
            id=uuid4(),
            project_id=project.id,
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            disk_usage=disk_usage,
            request_count=request_count,
            error_count=error_count,
            response_time=response_time
        )
        
        db.add(metric)
        db.commit()
        
        return {"message": "Metrics recorded"}
        
    except Exception as e:
        logger.error(f"Metrics recording error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to record metrics")


# ===================== Alerts =====================

@router.get("/alerts")
async def get_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    only_active: bool = True
):
    """Get user alerts"""
    query = db.query(Alert).filter(Alert.user_id == current_user.id)
    
    if only_active:
        query = query.filter(Alert.is_resolved == False)
    
    alerts = query.order_by(Alert.created_at.desc()).all()
    
    return [
        {
            "id": str(a.id),
            "title": a.title,
            "message": a.message,
            "type": a.alert_type,
            "severity": a.severity,
            "is_resolved": a.is_resolved,
            "created_at": a.created_at
        }
        for a in alerts
    ]


@router.post("/alerts")
async def create_alert(
    title: str,
    message: str,
    alert_type: str = "warning",
    severity: str = "medium",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create alert"""
    try:
        alert = Alert(
            id=uuid4(),
            user_id=current_user.id,
            title=title,
            message=message,
            alert_type=alert_type,
            severity=severity
        )
        
        db.add(alert)
        db.commit()
        
        # TODO: Send notification (email, slack, etc)
        
        return {
            "id": str(alert.id),
            "status": "created"
        }
        
    except Exception as e:
        logger.error(f"Alert creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create alert")


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Resolve alert"""
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_resolved = True
    alert.resolved_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Alert resolved"}


# ===================== Health Dashboard =====================

@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get monitoring dashboard"""
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    
    project_stats = []
    for project in projects:
        metrics = db.query(Metrics).filter(
            Metrics.project_id == project.id,
            Metrics.timestamp >= datetime.utcnow() - timedelta(hours=24)
        ).all()
        
        alerts = db.query(Alert).filter(
            Alert.user_id == current_user.id,
            Alert.is_resolved == False
        ).count()
        
        project_stats.append({
            "id": str(project.id),
            "name": project.name,
            "status": "healthy" if not alerts else "warning",
            "metrics_count": len(metrics),
            "active_alerts": alerts
        })
    
    return {
        "total_projects": len(projects),
        "projects": project_stats,
        "system_status": "operational"
    }


# ===================== Performance Analytics =====================

@router.get("/analytics/performance")
async def get_performance_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = 30
):
    """Get performance analytics"""
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    
    start_time = datetime.utcnow() - timedelta(days=days)
    
    total_requests = 0
    total_errors = 0
    avg_response_time = 0
    
    all_metrics = []
    for project in projects:
        metrics = db.query(Metrics).filter(
            Metrics.project_id == project.id,
            Metrics.timestamp >= start_time
        ).all()
        all_metrics.extend(metrics)
    
    if all_metrics:
        total_requests = sum(m.request_count for m in all_metrics)
        total_errors = sum(m.error_count for m in all_metrics)
        response_times = [m.response_time for m in all_metrics if m.response_time]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
    
    return {
        "period": f"last_{days}_days",
        "total_requests": total_requests,
        "total_errors": total_errors,
        "error_rate": (total_errors / total_requests * 100) if total_requests > 0 else 0,
        "avg_response_time_ms": round(avg_response_time, 2),
        "uptime_percent": 99.9  # TODO: Calculate from metrics
    }
