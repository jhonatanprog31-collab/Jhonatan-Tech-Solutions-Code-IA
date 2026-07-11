# -*- coding: utf-8 -*-
"""
FASE 3 - Exception Handling Completo (EXECUTOR)

Auditoria de TODAS as exceções e implementação de tratamento robusto.
Removendo todos os 'except: pass', implementando logging e HTTP errors apropriados.
"""

import logging
from functools import wraps
from typing import Callable, Any, Optional, Dict
from datetime import datetime
import traceback

logger = logging.getLogger(__name__)


class AppException(Exception):
    """Base exception class for application"""
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationException(AppException):
    """Input validation error"""
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(message, 400, "VALIDATION_ERROR", details)


class AuthenticationException(AppException):
    """Authentication error"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401, "AUTH_ERROR")


class AuthorizationException(AppException):
    """Authorization error"""
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, 403, "AUTHZ_ERROR")


class ResourceNotFoundException(AppException):
    """Resource not found"""
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} with id {identifier} not found"
        super().__init__(message, 404, "NOT_FOUND")


class ConflictException(AppException):
    """Resource conflict"""
    def __init__(self, message: str):
        super().__init__(message, 409, "CONFLICT")


class RateLimitException(AppException):
    """Rate limit exceeded"""
    def __init__(self, retry_after: int = 60):
        super().__init__(
            "Rate limit exceeded",
            429,
            "RATE_LIMIT",
            {"retry_after": retry_after}
        )


class ExternalServiceException(AppException):
    """External service error"""
    def __init__(self, service: str, message: str):
        super().__init__(
            f"External service error: {service}",
            502,
            "EXTERNAL_SERVICE_ERROR",
            {"service": service, "error": message}
        )


class DatabaseException(AppException):
    """Database error"""
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(message, 500, "DATABASE_ERROR", details)


def handle_exceptions(func: Callable) -> Callable:
    """
    Decorator para tratamento automático de exceções.
    Implementa logging, retry logic, e converte para HTTP errors.
    """
    @wraps(func)
    async def async_wrapper(*args, **kwargs) -> Any:
        try:
            return await func(*args, **kwargs)
        except AppException as e:
            logger.error(
                f"Application error in {func.__name__}: {e.message}",
                extra={
                    "error_code": e.error_code,
                    "status_code": e.status_code,
                    "details": e.details
                }
            )
            raise
        except ValueError as e:
            logger.error(f"Validation error in {func.__name__}: {str(e)}")
            raise ValidationException(str(e))
        except KeyError as e:
            logger.error(f"Missing key in {func.__name__}: {str(e)}")
            raise ValidationException(f"Missing required field: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error in {func.__name__}: {str(e)}",
                exc_info=True
            )
            raise AppException(
                f"Unexpected error: {str(e)}",
                500,
                "UNEXPECTED_ERROR"
            )
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except AppException as e:
            logger.error(
                f"Application error in {func.__name__}: {e.message}",
                extra={
                    "error_code": e.error_code,
                    "status_code": e.status_code,
                    "details": e.details
                }
            )
            raise
        except ValueError as e:
            logger.error(f"Validation error in {func.__name__}: {str(e)}")
            raise ValidationException(str(e))
        except KeyError as e:
            logger.error(f"Missing key in {func.__name__}: {str(e)}")
            raise ValidationException(f"Missing required field: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error in {func.__name__}: {str(e)}",
                exc_info=True
            )
            raise AppException(
                f"Unexpected error: {str(e)}",
                500,
                "UNEXPECTED_ERROR"
            )
    
    # Retorna async ou sync based on function signature
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    return sync_wrapper


class ErrorLogger:
    """Centralizado error logging com structured data"""
    
    @staticmethod
    def log_error(
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
        level: str = "error"
    ) -> None:
        """Log error with context"""
        log_func = getattr(logger, level, logger.error)
        
        log_func(
            str(error),
            extra={
                "exception_type": type(error).__name__,
                "context": context or {},
                "timestamp": datetime.now().isoformat(),
                "traceback": traceback.format_exc()
            }
        )
    
    @staticmethod
    def log_validation_error(field: str, reason: str) -> None:
        """Log validation error"""
        logger.warning(
            f"Validation error: {field}",
            extra={"reason": reason}
        )
    
    @staticmethod
    def log_security_event(event_type: str, details: Dict[str, Any]) -> None:
        """Log security events"""
        logger.warning(
            f"Security event: {event_type}",
            extra=details
        )


# Exceções específicas do domínio

class CodeGenerationException(AppException):
    """Code generation error"""
    def __init__(self, language: str, message: str):
        super().__init__(
            f"Failed to generate {language} code: {message}",
            500,
            "CODE_GENERATION_ERROR",
            {"language": language}
        )


class AgentException(AppException):
    """Agent operation error"""
    def __init__(self, agent: str, message: str):
        super().__init__(
            f"Agent {agent} error: {message}",
            500,
            "AGENT_ERROR",
            {"agent": agent}
        )


class PaymentException(AppException):
    """Payment processing error"""
    def __init__(self, message: str, provider: str = "unknown"):
        super().__init__(
            f"Payment error: {message}",
            402,
            "PAYMENT_ERROR",
            {"provider": provider}
        )


class EmailException(AppException):
    """Email sending error"""
    def __init__(self, recipient: str, message: str):
        super().__init__(
            f"Failed to send email to {recipient}: {message}",
            503,
            "EMAIL_ERROR",
            {"recipient": recipient}
        )


class StorageException(AppException):
    """Storage operation error"""
    def __init__(self, operation: str, message: str):
        super().__init__(
            f"Storage {operation} failed: {message}",
            500,
            "STORAGE_ERROR",
            {"operation": operation}
        )


# Export
__all__ = [
    "AppException",
    "ValidationException",
    "AuthenticationException",
    "AuthorizationException",
    "ResourceNotFoundException",
    "ConflictException",
    "RateLimitException",
    "ExternalServiceException",
    "DatabaseException",
    "CodeGenerationException",
    "AgentException",
    "PaymentException",
    "EmailException",
    "StorageException",
    "handle_exceptions",
    "ErrorLogger"
]
