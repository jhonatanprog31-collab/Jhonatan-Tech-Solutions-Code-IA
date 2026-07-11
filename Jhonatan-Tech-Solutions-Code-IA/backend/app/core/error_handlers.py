# -*- coding: utf-8 -*-
"""
FASE 3 - Global Error Handlers para FastAPI

Implementa tratamento centralizado de exceções em todos os endpoints.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging
from datetime import datetime
from typing import Any, Dict

from app.core.exceptions import (
    AppException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    ErrorLogger
)

logger = logging.getLogger(__name__)


def setup_error_handlers(app: FastAPI) -> None:
    """Configure all error handlers for FastAPI application"""
    
    # ==================== CUSTOM EXCEPTIONS ====================
    
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        """Handle application exceptions"""
        
        error_response = {
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "timestamp": datetime.now().isoformat(),
                "path": str(request.url.path),
                "method": request.method
            }
        }
        
        # Log based on severity
        if exc.status_code >= 500:
            logger.error(f"Server error: {exc.message}", extra=error_response)
        elif exc.status_code >= 400:
            logger.warning(f"Client error: {exc.message}", extra=error_response)
        
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response
        )
    
    # ==================== VALIDATION ERRORS ====================
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ) -> JSONResponse:
        """Handle Pydantic validation errors"""
        
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(loc) for loc in error["loc"][1:]),
                "type": error["type"],
                "message": error["msg"]
            })
        
        logger.warning(f"Validation error: {len(errors)} errors", extra={"errors": errors})
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": {"validation_errors": errors},
                    "timestamp": datetime.now().isoformat()
                }
            }
        )
    
    # ==================== GENERIC EXCEPTIONS ====================
    
    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request,
        exc: Exception
    ) -> JSONResponse:
        """Handle any unhandled exceptions"""
        
        logger.error(
            f"Unhandled exception: {str(exc)}",
            exc_info=True,
            extra={
                "path": str(request.url.path),
                "method": request.method,
                "exception_type": type(exc).__name__
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred",
                    "details": {
                        "exception_type": type(exc).__name__,
                        "suggestion": "Please contact support if issue persists"
                    },
                    "timestamp": datetime.now().isoformat()
                }
            }
        )


# Middleware para rastreamento de requisições

class RequestTracingMiddleware:
    """Middleware para trace de requisições e timing"""
    
    def __init__(self, app: FastAPI):
        self.app = app
    
    async def __call__(self, request: Request, call_next):
        # Extract request info
        start_time = datetime.now()
        request_id = request.headers.get("X-Request-ID", "no-id")
        
        logger.info(
            f"Request started",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else "unknown"
            }
        )
        
        try:
            response = await call_next(request)
        except Exception as e:
            elapsed_time = (datetime.now() - start_time).total_seconds()
            logger.error(
                f"Request failed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "elapsed_time": elapsed_time,
                    "error": str(e)
                },
                exc_info=True
            )
            raise
        
        # Log response
        elapsed_time = (datetime.now() - start_time).total_seconds()
        logger.info(
            f"Request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "elapsed_time": elapsed_time
            }
        )
        
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(elapsed_time)
        
        return response
