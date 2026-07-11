# -*- coding: utf-8 -*-
"""
FASE 2 - Agents API Routes (COMPLETO)

Expõe funcionalidade de geração de código e análise através de API REST.
Endpoints completos para todas as operações de agentes.
"""

from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.orm import Session
from typing import Optional, Dict, List, Any
import logging
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.agents import (
    get_orchestrator,
    get_pipeline,
    ComplexityLevel,
    AgentOrchestrator,
    CodeGenerationPipeline
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/agents", tags=["Code Generation Agents"])


# ==================== PYDANTIC MODELS ====================

class CodeGenerationRequest(BaseModel):
    """Request model for code generation"""
    prompt: str = Field(..., description="Code generation prompt")
    language: str = Field(..., description="Programming language")
    framework: Optional[str] = Field(None, description="Optional framework")
    complexity: str = Field("intermediate", description="Complexity level")
    include_tests: bool = Field(True, description="Generate tests")
    include_docs: bool = Field(True, description="Generate documentation")


class CodeAnalysisRequest(BaseModel):
    """Request model for code analysis"""
    code: str = Field(..., description="Code to analyze")
    language: str = Field(..., description="Programming language")


class CodeRefactoringRequest(BaseModel):
    """Request model for code refactoring"""
    code: str = Field(..., description="Code to refactor")
    language: str = Field(..., description="Programming language")
    target: str = Field("performance", description="Optimization target")


class MultiLanguageRequest(BaseModel):
    """Request for multi-language code generation"""
    description: str = Field(..., description="Project description")
    languages: List[str] = Field(..., description="List of languages")
    complexity: str = Field("intermediate", description="Complexity level")


class CodeGenerationResponse(BaseModel):
    """Response model for code generation"""
    code: str
    language: str
    framework: Optional[str]
    complexity: str
    quality_score: float
    explanation: str
    tests: Optional[str] = None
    documentation: Optional[str] = None


class AgentInfoResponse(BaseModel):
    """Response model for agent info"""
    name: str
    language: str
    version: str
    supported_frameworks: List[str]
    best_practices: Dict[str, List[str]]


# ==================== ENDPOINTS ====================

@router.get("/supported-languages")
async def get_supported_languages(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get all supported languages"""
    try:
        orchestrator = get_orchestrator()
        languages = orchestrator.get_supported_languages()
        
        logger.info(f"User {current_user.id} requested supported languages")
        
        return {
            "count": len(languages),
            "languages": languages,
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Error getting supported languages: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get languages")


@router.get("/agent-info/{language}")
async def get_agent_info(
    language: str,
    current_user: User = Depends(get_current_user)
) -> AgentInfoResponse:
    """Get information about specific agent"""
    try:
        orchestrator = get_orchestrator()
        agent = orchestrator.get_agent(language)
        
        # Map language name
        language_names = {
            "python": "Python",
            "javascript": "JavaScript",
            "go": "Go",
            "java": "Java",
            "csharp": "C#",
            "php": "PHP",
            "rust": "Rust",
            "typescript": "TypeScript"
        }
        
        logger.info(f"User {current_user.id} requested info for {language}")
        
        return AgentInfoResponse(
            name=language_names.get(language, language),
            language=language,
            version="3.0.0",
            supported_frameworks=agent.supported_frameworks,
            best_practices=agent.get_best_practices()
        )
    except ValueError:
        raise HTTPException(status_code=404, detail=f"Language {language} not supported")
    except Exception as e:
        logger.error(f"Error getting agent info: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get agent info")


@router.post("/generate")
async def generate_code(
    request: CodeGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> CodeGenerationResponse:
    """Generate code using specified agent"""
    try:
        logger.info(f"User {current_user.id} generating {request.language} code")
        
        orchestrator = get_orchestrator()
        
        # Validate language
        if request.language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Language {request.language} not supported")
        
        # Validate complexity
        try:
            complexity = ComplexityLevel(request.complexity)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid complexity: {request.complexity}")
        
        # Generate code
        generated = orchestrator.generate_code(
            prompt=request.prompt,
            language=request.language,
            framework=request.framework,
            complexity=complexity,
            include_tests=request.include_tests,
            include_docs=request.include_docs
        )
        
        # Generate tests if requested
        tests = None
        if request.include_tests:
            tests = orchestrator.generate_tests(generated.code, request.language, request.framework)
        
        # Generate documentation if requested
        docs = None
        if request.include_docs:
            docs = orchestrator.generate_documentation(generated.code, request.language, request.framework)
        
        logger.info(f"Generated code for user {current_user.id} - Quality: {generated.quality.overall_score}")
        
        return CodeGenerationResponse(
            code=generated.code,
            language=generated.language,
            framework=generated.framework,
            complexity=request.complexity,
            quality_score=generated.quality.overall_score,
            explanation=generated.explanation,
            tests=tests,
            documentation=docs
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Code generation failed")


@router.post("/generate-multi-language")
async def generate_multi_language(
    request: MultiLanguageRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Generate code in multiple languages for same project"""
    try:
        logger.info(f"User {current_user.id} generating multi-language code: {request.languages}")
        
        orchestrator = get_orchestrator()
        
        # Validate languages
        supported = orchestrator.get_supported_languages()
        invalid = [lang for lang in request.languages if lang not in supported]
        if invalid:
            raise HTTPException(status_code=400, detail=f"Unsupported languages: {invalid}")
        
        # Validate complexity
        try:
            complexity = ComplexityLevel(request.complexity)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid complexity: {request.complexity}")
        
        # Generate for all languages
        results = orchestrator.generate_multi_language_project(
            project_description=request.description,
            languages=request.languages,
            complexity=complexity
        )
        
        # Format response
        generated_code = {}
        for lang, generated in results.items():
            if generated:
                generated_code[lang] = {
                    "code": generated.code,
                    "quality_score": generated.quality.overall_score,
                    "status": "success"
                }
            else:
                generated_code[lang] = {"status": "failed"}
        
        logger.info(f"Generated multi-language code for user {current_user.id}")
        
        return {
            "project_description": request.description,
            "languages": request.languages,
            "generated_code": generated_code,
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multi-language generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Multi-language generation failed")


@router.post("/analyze")
async def analyze_code(
    request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Analyze code quality"""
    try:
        logger.info(f"User {current_user.id} analyzing {request.language} code")
        
        orchestrator = get_orchestrator()
        
        # Validate language
        if request.language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Language {request.language} not supported")
        
        # Analyze
        quality, issues = orchestrator.analyze_code(request.code, request.language)
        
        return {
            "language": request.language,
            "quality_scores": {
                "complexity": quality.complexity_score,
                "code_quality": quality.quality_score,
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
            ],
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail="Code analysis failed")


@router.post("/refactor")
async def refactor_code(
    request: CodeRefactoringRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Refactor code for optimization"""
    try:
        logger.info(f"User {current_user.id} refactoring {request.language} code for {request.target}")
        
        orchestrator = get_orchestrator()
        
        # Validate language
        if request.language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Language {request.language} not supported")
        
        # Validate target
        valid_targets = ["performance", "readability", "security", "maintainability"]
        if request.target not in valid_targets:
            raise HTTPException(status_code=400, detail=f"Invalid target: {request.target}")
        
        # Refactor
        refactored = orchestrator.refactor_code(
            request.code,
            request.language,
            request.target
        )
        
        # Analyze after refactoring
        quality_before, _ = orchestrator.analyze_code(request.code, request.language)
        quality_after, _ = orchestrator.analyze_code(refactored, request.language)
        
        return {
            "original_code": request.code,
            "refactored_code": refactored,
            "target": request.target,
            "quality_improvement": quality_after.overall_score - quality_before.overall_score,
            "quality_before": quality_before.overall_score,
            "quality_after": quality_after.overall_score,
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Code refactoring error: {str(e)}")
        raise HTTPException(status_code=500, detail="Code refactoring failed")


@router.post("/generate-tests")
async def generate_tests(
    request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Generate tests for code"""
    try:
        logger.info(f"User {current_user.id} generating tests for {request.language}")
        
        orchestrator = get_orchestrator()
        
        # Validate language
        if request.language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Language {request.language} not supported")
        
        # Generate tests
        tests = orchestrator.generate_tests(request.code, request.language)
        
        return {
            "language": request.language,
            "original_code": request.code,
            "generated_tests": tests,
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Test generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Test generation failed")


@router.post("/generate-documentation")
async def generate_documentation(
    request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Generate documentation for code"""
    try:
        logger.info(f"User {current_user.id} generating docs for {request.language}")
        
        orchestrator = get_orchestrator()
        
        # Validate language
        if request.language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=400, detail=f"Language {request.language} not supported")
        
        # Generate documentation
        docs = orchestrator.generate_documentation(request.code, request.language)
        
        return {
            "language": request.language,
            "generated_documentation": docs,
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Documentation generation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Documentation generation failed")


@router.post("/full-pipeline")
async def execute_full_pipeline(
    request: CodeGenerationRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Execute complete code generation pipeline"""
    try:
        logger.info(f"User {current_user.id} executing full pipeline for {request.language}")
        
        pipeline = get_pipeline()
        
        # Validate complexity
        try:
            complexity = ComplexityLevel(request.complexity)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid complexity: {request.complexity}")
        
        # Execute pipeline
        result = pipeline.execute_full_pipeline(
            prompt=request.prompt,
            language=request.language,
            framework=request.framework,
            quality_threshold=8.0
        )
        
        logger.info(f"Pipeline execution complete for user {current_user.id} - Status: {result['status']}")
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Pipeline execution error: {str(e)}")
        raise HTTPException(status_code=500, detail="Pipeline execution failed")


@router.get("/metrics")
async def get_metrics(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get code generation metrics"""
    try:
        orchestrator = get_orchestrator()
        metrics = orchestrator.get_generation_metrics()
        
        return {
            "total_generations": metrics.get("total_generations", 0),
            "total_lines_generated": metrics.get("total_lines_generated", 0),
            "agents_used": list(metrics.get("agents_used", set())),
            "average_quality": metrics.get("average_quality", 0.0),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Error fetching metrics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch metrics")


@router.get("/best-practices/{language}")
async def get_best_practices(
    language: str,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get best practices for language"""
    try:
        orchestrator = get_orchestrator()
        
        # Validate language
        if language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=404, detail=f"Language {language} not supported")
        
        practices = orchestrator.get_best_practices(language)
        
        return {
            "language": language,
            "best_practices": practices,
            "status": "success"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching best practices: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch best practices")


@router.post("/architecture-suggestion")
async def suggest_architecture(
    description: str = Query(..., description="Project description"),
    language: str = Query(..., description="Programming language"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Suggest architecture for project"""
    try:
        orchestrator = get_orchestrator()
        
        # Validate language
        if language not in orchestrator.get_supported_languages():
            raise HTTPException(status_code=404, detail=f"Language {language} not supported")
        
        suggestion = orchestrator.suggest_architecture(description, language)
        
        return {
            "description": description,
            "language": language,
            "suggested_architecture": suggestion,
            "status": "success"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error suggesting architecture: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to suggest architecture")
