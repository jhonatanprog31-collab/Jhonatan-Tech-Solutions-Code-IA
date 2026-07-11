# -*- coding: utf-8 -*-
"""
FASE 2 - Integrated LLM Routes & Code Generation

Routes unificadas para:
- Code generation com fallback automático
- Code analysis
- Refactoring
- Documentation generation
- Project generation
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any, Tuple
import logging
import asyncio
from datetime import datetime
from uuid import UUID

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.llm import CodeGeneration, CodeLanguage, ComplexityLevel
from app.services.llm_provider import get_llm_provider, generate_code, generate_code_with_analysis
from app.services.prompt_engineer import get_prompt_engineer
from app.agents.base_agent import AgentRegistry

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/code", tags=["Code Generation"])


# ========== SCHEMAS ==========

from pydantic import BaseModel, Field



class CodeGenerationRequest(BaseModel):
    """Request to generate code"""
    prompt: str = Field(..., description="Code generation prompt")
    language: str = Field(..., description="Target language")
    framework: Optional[str] = Field(None, description="Optional framework")
    complexity: str = Field("intermediate", description="Complexity level")
    include_tests: bool = Field(True, description="Include tests")
    include_docs: bool = Field(True, description="Include documentation")


class CodeGenerationResponse(BaseModel):
    """Code generation response"""
    id: str
    prompt: str
    language: str
    framework: Optional[str]
    complexity: str
    generated_code: Optional[str]
    status: str
    model_used: Optional[str]
    tokens_used: Optional[int]
    generation_time: Optional[float]
    created_at: datetime


class CodeAnalysisRequest(BaseModel):
    """Request to analyze code"""
    code: str = Field(..., description="Code to analyze")
    language: str = Field(..., description="Programming language")


class RefactorRequest(BaseModel):
    """Request to refactor code"""
    code: str = Field(..., description="Code to refactor")
    language: str = Field(..., description="Programming language")
    target: str = Field("performance", description="Refactor target")


class ProjectGenerationRequest(BaseModel):
    """Request to generate entire project"""
    project_name: str
    project_type: str  # api, web, mobile, cli, lib
    language: str
    framework: Optional[str]
    description: str
    features: List[str] = []


# ========== ENDPOINTS ==========

@router.post("/generate", response_model=CodeGenerationResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_code_endpoint(
    request: CodeGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate code from prompt using LLM"""
    try:
        logger.info(f"Code generation request: {request.language}")
        
        # Create generation record
        generation = CodeGeneration(
            user_id=current_user.id,
            prompt=request.prompt,
            language=request.language,
            framework=request.framework,
            complexity=request.complexity,
            status="processing"
        )
        
        db.add(generation)
        db.commit()
        db.refresh(generation)
        
        # Process in background
        background_tasks.add_task(
            _process_generation,
            generation_id=str(generation.id),
            prompt=request.prompt,
            language=request.language,
            framework=request.framework,
            complexity=request.complexity,
            include_tests=request.include_tests,
            include_docs=request.include_docs
        )
        
        logger.info(f"Generation started: {generation.id}")
        
        return CodeGenerationResponse(
            id=str(generation.id),
            prompt=generation.prompt,
            language=generation.language,
            framework=generation.framework,
            complexity=generation.complexity,
            generated_code=None,
            status="processing",
            model_used=None,
            tokens_used=None,
            generation_time=None,
            created_at=generation.created_at
        )
    
    except Exception as e:
        logger.error(f"Generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def _process_generation(
    generation_id: str,
    prompt: str,
    language: str,
    framework: Optional[str],
    complexity: str,
    include_tests: bool,
    include_docs: bool
):
    """Process code generation in background"""
    from app.core.database import SessionLocal
    
    db = SessionLocal()
    try:
        generation = db.query(CodeGeneration).filter(
            CodeGeneration.id == generation_id
        ).first()
        
        if not generation:
            logger.error(f"Generation not found: {generation_id}")
            return
        
        # Get LLM provider
        llm = get_llm_provider()
        
        # Generate code
        result = await generate_code(
            prompt=prompt,
            language=language,
            framework=framework,
            complexity=complexity
        )
        
        if result.get("status") == "success":
            generation.generated_code = result.get("content")
            generation.tokens_used = result.get("tokens_used")
            generation.generation_time = result.get("generation_time")
            generation.model_used = result.get("model")
            generation.status = "completed"
            generation.is_complete = True
            
            # Generate tests if requested
            if include_tests and language in ["python", "javascript", "typescript"]:
                # TODO: Generate tests
                pass
            
            # Generate docs if requested
            if include_docs:
                # TODO: Generate documentation
                pass
        
        else:
            generation.status = "failed"
            generation.error_message = result.get("error")
        
        db.commit()
        logger.info(f"Generation completed: {generation_id}")
    
    except Exception as e:
        logger.error(f"Background generation error: {str(e)}")
        generation.status = "failed"
        generation.error_message = str(e)
        db.commit()
    
    finally:
        db.close()


@router.get("/generate/{generation_id}", response_model=CodeGenerationResponse)
async def get_generation(
    generation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get generation result"""
    generation = db.query(CodeGeneration).filter(
        CodeGeneration.id == generation_id,
        CodeGeneration.user_id == current_user.id
    ).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    return CodeGenerationResponse(
        id=str(generation.id),
        prompt=generation.prompt,
        language=generation.language,
        framework=generation.framework,
        complexity=generation.complexity,
        generated_code=generation.generated_code,
        status=generation.status,
        model_used=generation.model_used,
        tokens_used=generation.tokens_used,
        generation_time=generation.generation_time,
        created_at=generation.created_at
    )


@router.get("/generations")
async def list_generations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """List user's code generations"""
    generations = db.query(CodeGeneration).filter(
        CodeGeneration.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return [
        CodeGenerationResponse(
            id=str(g.id),
            prompt=g.prompt,
            language=g.language,
            framework=g.framework,
            complexity=g.complexity,
            generated_code=g.generated_code[:100] + "..." if g.generated_code else None,  # Preview
            status=g.status,
            model_used=g.model_used,
            tokens_used=g.tokens_used,
            generation_time=g.generation_time,
            created_at=g.created_at
        )
        for g in generations
    ]


@router.post("/analyze")
async def analyze_code(
    request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """Analyze code quality"""
    try:
        # Get appropriate agent
        agent = AgentRegistry.get_agent(request.language)
        
        quality, issues = agent.analyze_code(request.code)
        
        return {
            "quality": {
                "complexity": quality.complexity_score,
                "quality": quality.quality_score,
                "security": quality.security_score,
                "performance": quality.performance_score,
                "maintainability": quality.maintainability_score,
                "testability": quality.testability_score,
                "overall": quality.overall_score
            },
            "issues": [
                {
                    "severity": issue.severity,
                    "category": issue.category,
                    "message": issue.message,
                    "line": issue.line_number,
                    "suggestion": issue.suggestion
                }
                for issue in issues
            ]
        }
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor")
async def refactor_code(
    request: RefactorRequest,
    current_user: User = Depends(get_current_user)
):
    """Refactor code"""
    try:
        agent = AgentRegistry.get_agent(request.language)
        refactored = agent.refactor_code(request.code, request.target)
        
        return {
            "original": request.code[:100],
            "refactored": refactored,
            "target": request.target
        }
    
    except Exception as e:
        logger.error(f"Refactoring error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/project/generate")
async def generate_project(
    request: ProjectGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """Generate entire project"""
    try:
        from app.services.universal_generator import generate_project
        
        logger.info(f"Generating project: {request.project_name}")
        
        # Generate project files
        files = generate_project(
            request.project_name,
            request.project_type,
            request.language
        )
        
        # TODO: Save project to database and storage
        
        return {
            "project_name": request.project_name,
            "type": request.project_type,
            "language": request.language,
            "files": len(files),
            "status": "generating"
        }
    
    except Exception as e:
        logger.error(f"Project generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def list_languages():
    """List supported languages"""
    return {
        "languages": AgentRegistry.list_languages(),
        "total": len(AgentRegistry.list_languages())
    }


@router.get("/agents")
async def list_agents():
    """List all available agents"""
    agents = AgentRegistry.get_all_agents()
    
    return {
        "agents": [
            {
                "language": lang,
                "class": agent_class.__name__
            }
            for lang, agent_class in agents.items()
        ],
        "total": len(agents)
    }


@router.post("/templates")
async def create_template(
    name: str,
    description: str,
    category: str,
    language: str,
    template_text: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create custom prompt template"""
    # TODO: Implement template creation
    return {"status": "created"}


@router.get("/templates")
async def list_templates(language: Optional[str] = None):
    """List prompt templates"""
    engineer = get_prompt_engineer()
    templates = engineer.library.list_templates(language)
    
    return {
        "templates": [
            {
                "id": t.name.lower().replace(" ", "_"),
                "name": t.name,
                "category": t.category,
                "language": t.language,
                "framework": t.framework
            }
            for t in templates
        ],
        "total": len(templates)
    }
