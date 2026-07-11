# -*- coding: utf-8 -*-
"""
FASE 2 - Code Generation Routes (LLM Integration)
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User

router = APIRouter(prefix="/api/v1/code", tags=["Code Generation"])


@router.post("/generate")
async def generate_code(
    prompt: str,
    language: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate code (FASE 2)"""
    return {
        "message": "Code generation (FASE 2)",
        "status": "not_implemented"
    }


@router.post("/analyze")
async def analyze_code(
    code: str,
    language: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze code (FASE 2)"""
    return {
        "message": "Code analysis (FASE 2)",
        "status": "not_implemented"
    }


@router.get("/llm-providers")
async def get_llm_providers(current_user: User = Depends(get_current_user)):
    """Get available LLM providers (FASE 2)"""
    return {
        "providers": ["openai", "claude", "gemini", "deepseek", "mistral", "ollama"]
    }
