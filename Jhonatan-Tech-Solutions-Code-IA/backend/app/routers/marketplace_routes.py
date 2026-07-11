# -*- coding: utf-8 -*-
"""
FASE 9 - Marketplace Routes
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import Optional, List
import logging

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Template, Plugin
from uuid import uuid4

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/marketplace", tags=["Marketplace"])


# ===================== Templates =====================

@router.post("/templates")
async def publish_template(
    name: str,
    description: str,
    language: str,
    framework: Optional[str] = None,
    category: str = "general",
    source_code_url: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Publish template to marketplace"""
    try:
        template = Template(
            id=uuid4(),
            creator_id=current_user.id,
            name=name,
            description=description,
            language=language,
            framework=framework,
            category=category,
            source_code_url=source_code_url,
            is_public=True
        )
        
        db.add(template)
        db.commit()
        db.refresh(template)
        
        logger.info(f"Template published: {template.id}")
        
        return {
            "id": str(template.id),
            "name": template.name,
            "category": template.category,
            "created_at": template.created_at
        }
        
    except Exception as e:
        logger.error(f"Template publish error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to publish template")


@router.get("/templates")
async def list_templates(
    category: Optional[str] = None,
    language: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
):
    """List marketplace templates"""
    query = db.query(Template).filter(Template.is_public == True)
    
    if category:
        query = query.filter(Template.category == category)
    if language:
        query = query.filter(Template.language == language)
    
    templates = query.order_by(Template.downloads.desc()).offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(t.id),
            "name": t.name,
            "category": t.category,
            "language": t.language,
            "downloads": t.downloads,
            "rating": t.rating
        }
        for t in templates
    ]


@router.post("/templates/{template_id}/install")
async def install_template(
    template_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Install template (create project from template)"""
    template = db.query(Template).filter(Template.id == template_id).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Create project from template
    # TODO: Implement template cloning
    
    # Update download count
    template.downloads += 1
    db.commit()
    
    return {"message": "Template installed"}


@router.get("/templates/{template_id}")
async def get_template(template_id: str, db: Session = Depends(get_db)):
    """Get template details"""
    template = db.query(Template).filter(Template.id == template_id).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return {
        "id": str(template.id),
        "name": template.name,
        "description": template.description,
        "category": template.category,
        "language": template.language,
        "framework": template.framework,
        "downloads": template.downloads,
        "rating": template.rating
    }


# ===================== Plugins =====================

@router.post("/plugins")
async def publish_plugin(
    name: str,
    description: str,
    version: str,
    category: str = "general",
    install_url: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Publish plugin to marketplace"""
    try:
        plugin = Plugin(
            id=uuid4(),
            developer_id=current_user.id,
            name=name,
            description=description,
            version=version,
            category=category,
            install_url=install_url,
            is_active=True
        )
        
        db.add(plugin)
        db.commit()
        
        return {
            "id": str(plugin.id),
            "name": plugin.name,
            "version": plugin.version
        }
        
    except Exception as e:
        logger.error(f"Plugin publish error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to publish plugin")


@router.get("/plugins")
async def list_plugins(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
):
    """List marketplace plugins"""
    query = db.query(Plugin).filter(Plugin.is_active == True)
    
    if category:
        query = query.filter(Plugin.category == category)
    
    plugins = query.order_by(Plugin.downloads.desc()).offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "version": p.version,
            "category": p.category,
            "downloads": p.downloads,
            "rating": p.rating
        }
        for p in plugins
    ]


@router.post("/plugins/{plugin_id}/install")
async def install_plugin(
    plugin_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Install plugin"""
    plugin = db.query(Plugin).filter(Plugin.id == plugin_id).first()
    
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    # TODO: Implement plugin installation
    
    plugin.downloads += 1
    db.commit()
    
    return {"message": "Plugin installed"}


@router.post("/plugins/{plugin_id}/uninstall")
async def uninstall_plugin(
    plugin_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Uninstall plugin"""
    plugin = db.query(Plugin).filter(Plugin.id == plugin_id).first()
    
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    # TODO: Implement plugin uninstallation
    
    return {"message": "Plugin uninstalled"}


@router.post("/plugins/{plugin_id}/rate")
async def rate_plugin(
    plugin_id: str,
    rating: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Rate plugin (1-5 stars)"""
    if not (1 <= rating <= 5):
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    plugin = db.query(Plugin).filter(Plugin.id == plugin_id).first()
    
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    # TODO: Implement rating system with user tracking
    
    # Update average rating
    plugin.rating = rating  # Simplified
    db.commit()
    
    return {"message": "Plugin rated", "rating": plugin.rating}
