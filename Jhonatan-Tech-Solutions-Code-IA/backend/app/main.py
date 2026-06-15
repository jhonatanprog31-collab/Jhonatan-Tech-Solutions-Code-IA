# -*- coding: utf-8 -*-
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import logging
import sys
import os

# Ensure logs directory exists
log_dir = '/app/logs'
os.makedirs(log_dir, exist_ok=True)

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO")
log_file = os.path.join(log_dir, 'api.log')

# Create handlers with error catching
handlers = [logging.StreamHandler(sys.stdout)]

try:
    file_handler = logging.FileHandler(log_file, mode='a')
    handlers.append(file_handler)
except Exception as e:
    print(f"Warning: Could not create log file handler: {e}", file=sys.stderr)

logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="JHONATAN TECH SOLUTIONS CODE AI",
    description="AI-Powered Software Engineering Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database in memory
apps_db: Dict[str, Dict[str, Any]] = {}
codes_db: Dict[str, Dict[str, Any]] = {}

# ==================== MODELOS ====================

class CreateAppRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Application name")
    description: Optional[str] = Field(None, max_length=1000, description="Application description")
    framework: str = Field("python", description="Framework or language")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "My AI App",
                "description": "An intelligent application",
                "framework": "python"
            }
        }


class AppResponse(BaseModel):
    id: str = Field(description="Application ID")
    name: str = Field(description="Application name")
    description: Optional[str] = Field(description="Application description")
    framework: str = Field(description="Framework or language")
    created_at: str = Field(description="Creation timestamp")
    status: str = Field(description="Application status")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "My AI App",
                "description": "An intelligent application",
                "framework": "python",
                "created_at": "2024-01-01T12:00:00",
                "status": "active"
            }
        }


class GenerateCodeRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000, description="Code generation prompt")
    language: str = Field("python", description="Programming language")
    app_id: Optional[str] = Field(None, description="Associated application ID")

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Create a function to parse JSON",
                "language": "python",
                "app_id": None
            }
        }


class GenerateCodeResponse(BaseModel):
    id: str = Field(description="Code ID")
    code: str = Field(description="Generated code")
    language: str = Field(description="Programming language")
    created_at: str = Field(description="Creation timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "code": "def solution():\n    pass",
                "language": "python",
                "created_at": "2024-01-01T12:00:00"
            }
        }


class HealthResponse(BaseModel):
    status: str = Field(description="Health status")
    service: str = Field(description="Service name")
    timestamp: str = Field(description="Health check timestamp")
    version: str = Field(description="Service version")


class ErrorResponse(BaseModel):
    detail: str = Field(description="Error message")
    status_code: int = Field(description="HTTP status code")
    timestamp: str = Field(description="Error timestamp")


# ==================== MIDDLEWARE ====================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    logger.info(f"{request.method} {request.url.path}")
    try:
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise


# ==================== EXCEPTION HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.now().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "status_code": 500,
            "timestamp": datetime.now().isoformat()
        }
    )


# ==================== ENDPOINTS ====================

@app.get("/", tags=["Root"], response_model=Dict[str, Any])
async def root():
    """Root endpoint - Service information"""
    logger.info("Root endpoint accessed")
    return {
        "service": "JHONATAN TECH SOLUTIONS CODE AI",
        "version": "1.0.0",
        "status": "online",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "apps": "/api/apps",
            "generate": "/api/generate",
            "languages": "/api/code/languages",
            "status": "/api/status"
        }
    }


@app.get("/health", tags=["Health"], response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "JHONATAN CODE AI",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }


@app.get("/ping", tags=["Health"])
async def ping():
    """Ping endpoint"""
    return {"message": "pong", "timestamp": datetime.now().isoformat()}


@app.get("/api/status", tags=["Status"], response_model=Dict[str, Any])
async def status():
    """System status endpoint"""
    return {
        "status": "operational",
        "apps_count": len(apps_db),
        "codes_count": len(codes_db),
        "timestamp": datetime.now().isoformat()
    }


# ==================== APPS ENDPOINTS ====================

@app.post("/api/apps", status_code=201, tags=["Apps"], response_model=AppResponse)
async def create_app(request: CreateAppRequest):
    """Create a new application"""
    try:
        app_id = str(uuid.uuid4())
        new_app = {
            "id": app_id,
            "name": request.name,
            "description": request.description,
            "framework": request.framework,
            "created_at": datetime.now().isoformat(),
            "status": "active"
        }
        apps_db[app_id] = new_app
        logger.info(f"App created: {app_id} - {request.name}")
        return new_app
    except Exception as e:
        logger.error(f"Error creating app: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create application")


@app.get("/api/apps", tags=["Apps"], response_model=List[AppResponse])
async def list_apps(skip: int = 0, limit: int = 100):
    """List all applications"""
    try:
        apps_list = list(apps_db.values())
        return apps_list[skip:skip + limit]
    except Exception as e:
        logger.error(f"Error listing apps: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list applications")


@app.get("/api/apps/{app_id}", tags=["Apps"], response_model=AppResponse)
async def get_app(app_id: str):
    """Get a specific application"""
    if app_id not in apps_db:
        logger.warning(f"App not found: {app_id}")
        raise HTTPException(status_code=404, detail="Application not found")
    return apps_db[app_id]


@app.put("/api/apps/{app_id}", tags=["Apps"], response_model=AppResponse)
async def update_app(app_id: str, request: CreateAppRequest):
    """Update an application"""
    if app_id not in apps_db:
        logger.warning(f"App not found for update: {app_id}")
        raise HTTPException(status_code=404, detail="Application not found")
    
    try:
        apps_db[app_id].update({
            "name": request.name,
            "description": request.description,
            "framework": request.framework
        })
        logger.info(f"App updated: {app_id}")
        return apps_db[app_id]
    except Exception as e:
        logger.error(f"Error updating app: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update application")


@app.delete("/api/apps/{app_id}", tags=["Apps"])
async def delete_app(app_id: str):
    """Delete an application"""
    if app_id not in apps_db:
        logger.warning(f"App not found for deletion: {app_id}")
        raise HTTPException(status_code=404, detail="Application not found")
    
    try:
        del apps_db[app_id]
        logger.info(f"App deleted: {app_id}")
        return {"message": "Application deleted successfully", "app_id": app_id}
    except Exception as e:
        logger.error(f"Error deleting app: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete application")


# ==================== CODE GENERATION ENDPOINTS ====================

@app.post("/api/generate", tags=["Code Generation"], response_model=GenerateCodeResponse)
async def generate_code(request: GenerateCodeRequest):
    """Generate code from prompt"""
    try:
        code_id = str(uuid.uuid4())
        
        templates = {
            "python": f'# Generated Python code\n# Prompt: {request.prompt}\n\ndef solution():\n    """Your implementation here"""\n    pass',
            "javascript": f'// Generated JavaScript\n// Prompt: {request.prompt}\n\nfunction solution() {{\n    // Your implementation here\n}}\n\nmodule.exports = solution;',
            "typescript": f'// Generated TypeScript\n// Prompt: {request.prompt}\n\nexport function solution(): void {{\n    // Your implementation here\n}}',
            "go": f'package main\n\n// Generated Go code\n// Prompt: {request.prompt}\n\nfunc solution() {{\n    // Your implementation here\n}}',
            "rust": f'// Generated Rust code\n// Prompt: {request.prompt}\n\nfn solution() {{\n    // Your implementation here\n}}',
            "java": f'// Generated Java code\n// Prompt: {request.prompt}\n\npublic class Solution {{\n    public static void solution() {{\n        // Your implementation here\n    }}\n}}',
            "csharp": f'// Generated C# code\n// Prompt: {request.prompt}\n\npublic class Solution {{\n    public static void Solution() {{\n        // Your implementation here\n    }}\n}}',
            "php": f'<?php\n// Generated PHP code\n// Prompt: {request.prompt}\n\nfunction solution() {{\n    // Your implementation here\n}}\n?>'
        }
        
        code = templates.get(request.language, templates["python"])
        
        code_entry = {
            "id": code_id,
            "code": code,
            "language": request.language,
            "prompt": request.prompt,
            "app_id": request.app_id,
            "created_at": datetime.now().isoformat()
        }
        codes_db[code_id] = code_entry
        logger.info(f"Code generated: {code_id} - Language: {request.language}")
        
        return {
            "id": code_id,
            "code": code,
            "language": request.language,
            "created_at": code_entry["created_at"]
        }
    except Exception as e:
        logger.error(f"Error generating code: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate code")


@app.get("/api/generated-code", tags=["Code Generation"])
async def list_codes(skip: int = 0, limit: int = 100):
    """List all generated codes"""
    try:
        codes_list = list(codes_db.values())
        return codes_list[skip:skip + limit]
    except Exception as e:
        logger.error(f"Error listing codes: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list codes")


@app.get("/api/generated-code/{code_id}", tags=["Code Generation"])
async def get_code(code_id: str):
    """Get a specific generated code"""
    if code_id not in codes_db:
        logger.warning(f"Code not found: {code_id}")
        raise HTTPException(status_code=404, detail="Code not found")
    return codes_db[code_id]


@app.delete("/api/generated-code/{code_id}", tags=["Code Generation"])
async def delete_code(code_id: str):
    """Delete a generated code"""
    if code_id not in codes_db:
        logger.warning(f"Code not found for deletion: {code_id}")
        raise HTTPException(status_code=404, detail="Code not found")
    
    try:
        del codes_db[code_id]
        logger.info(f"Code deleted: {code_id}")
        return {"message": "Code deleted successfully", "code_id": code_id}
    except Exception as e:
        logger.error(f"Error deleting code: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete code")


# ==================== ANALYTICS ENDPOINTS ====================

@app.get("/api/analytics", tags=["Analytics"])
async def analytics():
    """Get application analytics"""
    try:
        return {
            "total_apps": len(apps_db),
            "total_generations": len(codes_db),
            "frameworks": list(set(app.get("framework") for app in apps_db.values())),
            "languages": list(set(code.get("language") for code in codes_db.values())),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get analytics")


# ==================== LANGUAGE ENDPOINTS ====================

@app.get("/api/code/languages", tags=["Code Generation"])
async def languages():
    """Get list of supported programming languages"""
    return {
        "languages": [
            "python",
            "javascript",
            "typescript",
            "go",
            "java",
            "csharp",
            "rust",
            "php"
        ],
        "count": 8
    }


# ==================== STARTUP EVENTS ====================

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Application starting up...")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Debug mode: {os.getenv('DEBUG', 'False')}")
    logger.info("Application started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Application shutting down...")
    logger.info(f"Final stats - Apps: {len(apps_db)}, Generated codes: {len(codes_db)}")
    logger.info("Application stopped")
