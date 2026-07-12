# -*- coding: utf-8 -*-
"""
Jhonatan Tech Solutions IA - Main FastAPI Application (FASE 1+)
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import logging
import sys
import os

# Ensure logs directory exists
log_dir = '/app/logs'
os.makedirs(log_dir, exist_ok=True)

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO")
log_file = os.path.join(log_dir, 'api.log')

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

# Initialize FastAPI app
app = FastAPI(
    title="Jhonatan Tech Solutions IA",
    description="Complete AI-Powered Development Platform with Code Generation, IDE, and Deployment",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Configuration
allowed_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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


# ==================== HEALTH ENDPOINTS ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Jhonatan Tech Solutions IA",
        "version": "3.0.0",
        "status": "online",
        "description": "AI-Powered Development Platform",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "auth": "/api/v1/auth",
            "code": "/api/v1/code",
            "projects": "/api/v1/projects",
        }
    }


@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "service": "Jhonatan Tech Solutions IA",
        "version": "3.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/ping")
async def ping():
    """Ping endpoint"""
    return {"message": "pong", "timestamp": datetime.now().isoformat()}


# ==================== IMPORT ROUTERS ====================

# FASE 1: Authentication
try:
    from app.routers.auth_routes import router as auth_router
    app.include_router(auth_router)
    logger.info("[OK] FASE 1: Authentication router loaded")
except Exception as e:
    logger.error(f"Failed to load authentication router: {str(e)}")

# FASE 2: Code Generation & LLM
try:
    from app.routers.code_generation_routes import router as code_gen_router
    app.include_router(code_gen_router)
    logger.info("[OK] FASE 2: Code Generation router loaded (NEW)")
except Exception as e:
    logger.warning(f"Code generation router not available: {str(e)}")

# FASE 2 (Legacy - kept for backward compatibility)
try:
    from app.routers.llm_routes import router as llm_router
    app.include_router(llm_router)
    logger.info("[OK] FASE 2: LLM & Code Generation router loaded (LEGACY)")
except Exception as e:
    logger.warning(f"LLM router not available: {str(e)}")

# FASE 3: IDE Online
try:
    from app.routers.ide_routes import router as ide_router
    app.include_router(ide_router)
    logger.info("[OK] FASE 3: IDE router loaded")
except Exception as e:
    logger.warning(f"IDE router not available: {str(e)}")

# FASE 4: Environment Execution
try:
    from app.routers.execution_routes import router as execution_router
    app.include_router(execution_router)
    logger.info("[OK] FASE 4: Execution router loaded")
except Exception as e:
    logger.warning(f"Execution router not available: {str(e)}")

# FASE 8: Project Management
try:
    from app.routers.projects_management_routes import router as projects_router
    app.include_router(projects_router)
    logger.info("[OK] FASE 8: Projects Management router loaded")
except Exception as e:
    logger.warning(f"Projects router not available: {str(e)}")

# FASE 9: Marketplace
try:
    from app.routers.marketplace_routes import router as marketplace_router
    app.include_router(marketplace_router)
    logger.info("[OK] FASE 9: Marketplace router loaded")
except Exception as e:
    logger.warning(f"Marketplace router not available: {str(e)}")

# FASE 11: Billing & Subscriptions
try:
    from app.routers.billing_routes import router as billing_router
    app.include_router(billing_router)
    logger.info("[OK] FASE 11: Billing router loaded")
except Exception as e:
    logger.warning(f"Billing router not available: {str(e)}")

# FASE 12: Monitoring
try:
    from app.routers.monitoring_routes import router as monitoring_router
    app.include_router(monitoring_router)
    logger.info("[OK] FASE 12: Monitoring router loaded")
except Exception as e:
    logger.warning(f"Monitoring router not available: {str(e)}")

# Admin Routes
try:
    from app.routers.admin import router as admin_router
    app.include_router(admin_router)
    logger.info("[OK] Admin router loaded")
except Exception as e:
    logger.warning(f"Admin router not available: {str(e)}")


# ==================== STARTUP/SHUTDOWN EVENTS ====================

@app.on_event("startup")
async def startup_event():
    """Application startup"""
    logger.info("=" * 70)
    logger.info("Jhonatan Tech Solutions IA - STARTING UP")
    logger.info("=" * 70)
    logger.info(f"Version: 3.0.0")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Debug mode: {os.getenv('DEBUG', 'False')}")
    logger.info("Application started successfully")
    logger.info("=" * 70)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("=" * 70)
    logger.info("Jhonatan Tech Solutions IA - SHUTTING DOWN")
    logger.info("=" * 70)
    logger.info("Application stopped")
    logger.info("=" * 70)


# ==================== DEBUG ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
