# -*- coding: utf-8 -*-
"""
FASE 2 - Code Generation Routes (LLM Integration)
"""

from fastapi import APIRouter, HTTPException, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List
import logging

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.schemas.llm import (
    CodeGenerationRequest,
    CodeGenerationResponse,
    CodeAnalysisRequest,
    CodeAnalysisResponse,
    LLMConfigCreate,
    LLMConfigResponse,
    PromptTemplateCreate,
    PromptTemplateResponse,
)
from app.services.llm_service import LLMService, CodeAnalysisService, PromptEngineeringService
from app.models.llm import CodeGeneration, CodeAnalysis, LLMConfig, PromptTemplate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/code", tags=["Code Generation"])


# ===================== Code Generation =====================

@router.post("/generate", response_model=CodeGenerationResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_code(
    request: CodeGenerationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate code from prompt"""
    try:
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
        
        # Run generation in background
        background_tasks.add_task(
            _process_code_generation,
            generation_id=str(generation.id),
            prompt=request.prompt,
            language=request.language,
            provider=request.llm_provider or "openai"
        )
        
        logger.info(f"Code generation started: {generation.id}")
        
        return {
            "id": str(generation.id),
            "prompt": generation.prompt,
            "language": generation.language,
            "framework": generation.framework,
            "complexity": generation.complexity,
            "generated_code": None,
            "status": "processing",
            "model_used": None,
            "created_at": generation.created_at
        }
        
    except Exception as e:
        logger.error(f"Code generation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Code generation failed"
        )


async def _process_code_generation(generation_id: str, prompt: str, language: str, provider: str, db: Session = None):
    """Process code generation in background"""
    from app.core.database import SessionLocal
    if db is None:
        db = SessionLocal()
    
    try:
        generation = db.query(CodeGeneration).filter(CodeGeneration.id == generation_id).first()
        if not generation:
            return
        
        # Enhance prompt
        enhanced_prompt = PromptEngineeringService.optimize_prompt(prompt, language.value, generation.framework)
        
        # Generate code
        result = LLMService.generate_code(enhanced_prompt, language.value, provider)
        
        if result.get("status") == "success":
            generation.generated_code = result.get("code")
            generation.tokens_used = result.get("tokens_used")
            generation.generation_time = result.get("generation_time")
            generation.model_used = result.get("model_used")
            generation.status = "completed"
            generation.is_complete = True
        else:
            generation.status = "failed"
            generation.error_message = result.get("error")
        
        db.commit()
        logger.info(f"Code generation completed: {generation_id}")
        
    except Exception as e:
        logger.error(f"Background generation error: {str(e)}")
        if db:
            db.close()


@router.get("/generate/{generation_id}", response_model=CodeGenerationResponse)
async def get_generation(
    generation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get code generation result"""
    generation = db.query(CodeGeneration).filter(
        CodeGeneration.id == generation_id,
        CodeGeneration.user_id == current_user.id
    ).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    return generation


@router.get("/generations", response_model=List[CodeGenerationResponse])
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
    
    return generations


# ===================== Code Analysis =====================

@router.post("/analyze", response_model=CodeAnalysisResponse)
async def analyze_code(
    request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze code quality"""
    try:
        # Analyze
        analysis_result = CodeAnalysisService.analyze_code(request.code, request.language.value)
        
        # Store analysis
        analysis = CodeAnalysis(
            user_id=current_user.id,
            code=request.code,
            language=request.language,
            complexity_score=analysis_result.get("complexity_score"),
            quality_score=analysis_result.get("quality_score"),
            security_score=analysis_result.get("security_score"),
            performance_score=analysis_result.get("performance_score"),
            issues=analysis_result.get("issues", []),
            suggestions=analysis_result.get("suggestions", []),
            best_practices=analysis_result.get("best_practices", []),
            analysis_data=analysis_result
        )
        
        db.add(analysis)
        db.commit()
        
        return analysis
        
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Code analysis failed"
        )


# ===================== LLM Configuration =====================

@router.post("/llm/config", response_model=LLMConfigResponse, status_code=status.HTTP_201_CREATED)
async def create_llm_config(
    request: LLMConfigCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create LLM configuration"""
    try:
        config = LLMConfig(
            user_id=current_user.id,
            provider=request.provider,
            api_key=request.api_key,
            model_name=request.model_name,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p
        )
        
        db.add(config)
        db.commit()
        db.refresh(config)
        
        logger.info(f"LLM config created: {config.id}")
        
        return config
        
    except Exception as e:
        logger.error(f"Config creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create LLM configuration"
        )


@router.get("/llm/config", response_model=List[LLMConfigResponse])
async def list_llm_configs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's LLM configurations"""
    configs = db.query(LLMConfig).filter(
        LLMConfig.user_id == current_user.id
    ).all()
    
    return configs


@router.delete("/llm/config/{config_id}")
async def delete_llm_config(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete LLM configuration"""
    config = db.query(LLMConfig).filter(
        LLMConfig.id == config_id,
        LLMConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    
    db.delete(config)
    db.commit()
    
    return {"message": "Configuration deleted"}


# ===================== Prompt Templates =====================

@router.post("/templates", response_model=PromptTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    request: PromptTemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create prompt template"""
    try:
        template = PromptTemplate(
            user_id=current_user.id,
            name=request.name,
            description=request.description,
            template_text=request.template_text,
            variables=request.variables,
            language=request.language,
            framework=request.framework,
            is_public=request.is_public
        )
        
        db.add(template)
        db.commit()
        db.refresh(template)
        
        return template
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create template"
        )


@router.get("/templates", response_model=List[PromptTemplateResponse])
async def list_templates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    language: Optional[str] = None
):
    """List prompt templates"""
    query = db.query(PromptTemplate).filter(
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_public == True)
    )
    
    if language:
        query = query.filter(PromptTemplate.language == language)
    
    return query.all()


# ===================== Pre-built Generators =====================

@router.post("/generate-backend")
async def generate_backend(
    description: str,
    framework: str = "FastAPI",
    language: str = "python",
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """Generate complete backend application"""
    try:
        prompt = PromptEngineeringService.create_backend_prompt(description, framework, language)
        
        generation = CodeGeneration(
            user_id=current_user.id,
            prompt=prompt,
            language=language,
            framework=framework,
            status="processing"
        )
        
        db.add(generation)
        db.commit()
        
        if background_tasks:
            background_tasks.add_task(
                _process_code_generation,
                generation_id=str(generation.id),
                prompt=prompt,
                language=language,
                provider="openai"
            )
        
        return {"id": str(generation.id), "status": "processing"}
        
    except Exception as e:
        logger.error(f"Backend generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Generation failed")


@router.post("/generate-frontend")
async def generate_frontend(
    description: str,
    framework: str = "React",
    language: str = "javascript",
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """Generate complete frontend application"""
    try:
        prompt = PromptEngineeringService.create_frontend_prompt(description, framework, language)
        
        generation = CodeGeneration(
            user_id=current_user.id,
            prompt=prompt,
            language=language,
            framework=framework,
            status="processing"
        )
        
        db.add(generation)
        db.commit()
        
        if background_tasks:
            background_tasks.add_task(
                _process_code_generation,
                generation_id=str(generation.id),
                prompt=prompt,
                language=language,
                provider="openai"
            )
        
        return {"id": str(generation.id), "status": "processing"}
        
    except Exception as e:
        logger.error(f"Frontend generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Generation failed")
