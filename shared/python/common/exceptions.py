"""
Custom exceptions for microservices.
"""

from typing import Optional, Any


class AppException(Exception):
    """
    Base exception for application errors.
    
    All custom exceptions should inherit from this class.
    """
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: Optional[str] = None,
        details: Optional[dict] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or "INTERNAL_ERROR"
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary for JSON response."""
        return {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "details": self.details,
            }
        }


class NotFoundException(AppException):
    """Resource not found exception."""
    
    def __init__(
        self,
        resource: str,
        identifier: Any = None,
        message: Optional[str] = None,
    ):
        if message is None:
            if identifier:
                message = f"{resource} with id '{identifier}' not found"
            else:
                message = f"{resource} not found"
        
        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND",
            details={"resource": resource, "identifier": str(identifier) if identifier else None},
        )


class UnauthorizedException(AppException):
    """Unauthorized access exception."""
    
    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[dict] = None,
    ):
        super().__init__(
            message=message,
            status_code=401,
            error_code="UNAUTHORIZED",
            details=details or {},
        )


class ForbiddenException(AppException):
    """Forbidden access exception."""
    
    def __init__(
        self,
        message: str = "You don't have permission to access this resource",
        details: Optional[dict] = None,
    ):
        super().__init__(
            message=message,
            status_code=403,
            error_code="FORBIDDEN",
            details=details or {},
        )


class ValidationException(AppException):
    """Validation error exception."""
    
    def __init__(
        self,
        message: str = "Validation failed",
        errors: Optional[list[dict]] = None,
    ):
        super().__init__(
            message=message,
            status_code=422,
            error_code="VALIDATION_ERROR",
            details={"errors": errors or []},
        )


class ConflictException(AppException):
    """Resource conflict exception (e.g., duplicate)."""
    
    def __init__(
        self,
        resource: str,
        message: Optional[str] = None,
        details: Optional[dict] = None,
    ):
        if message is None:
            message = f"{resource} already exists"
        
        super().__init__(
            message=message,
            status_code=409,
            error_code="CONFLICT",
            details=details or {"resource": resource},
        )


class ServiceUnavailableException(AppException):
    """External service unavailable exception."""
    
    def __init__(
        self,
        service: str,
        message: Optional[str] = None,
        details: Optional[dict] = None,
    ):
        if message is None:
            message = f"{service} is currently unavailable"
        
        super().__init__(
            message=message,
            status_code=503,
            error_code="SERVICE_UNAVAILABLE",
            details=details or {"service": service},
        )


class RateLimitException(AppException):
    """Rate limit exceeded exception."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded. Please try again later.",
        retry_after: Optional[int] = None,
    ):
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED",
            details={"retry_after": retry_after} if retry_after else {},
        )


class BadRequestException(AppException):
    """Bad request exception."""
    
    def __init__(
        self,
        message: str = "Bad request",
        details: Optional[dict] = None,
    ):
        super().__init__(
            message=message,
            status_code=400,
            error_code="BAD_REQUEST",
            details=details or {},
        )
