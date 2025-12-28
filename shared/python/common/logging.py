"""
Structured logging utilities for microservices.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Optional, Any
from contextvars import ContextVar

# Context variable for request tracing
trace_id_var: ContextVar[Optional[str]] = ContextVar("trace_id", default=None)
request_id_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)


class JSONFormatter(logging.Formatter):
    """
    JSON log formatter for structured logging.
    
    Produces logs in JSON format suitable for log aggregation systems
    like CloudWatch, ELK, etc.
    """
    
    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "service": self.service_name,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add trace context if available
        trace_id = trace_id_var.get()
        if trace_id:
            log_record["trace_id"] = trace_id
        
        request_id = request_id_var.get()
        if request_id:
            log_record["request_id"] = request_id
        
        # Add exception info if present
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_fields"):
            log_record.update(record.extra_fields)
        
        return json.dumps(log_record)


class ConsoleFormatter(logging.Formatter):
    """
    Colored console formatter for local development.
    """
    
    COLORS = {
        "DEBUG": "\033[36m",     # Cyan
        "INFO": "\033[32m",      # Green
        "WARNING": "\033[33m",   # Yellow
        "ERROR": "\033[31m",     # Red
        "CRITICAL": "\033[35m",  # Magenta
    }
    RESET = "\033[0m"
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        color = self.COLORS.get(record.levelname, "")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Build prefix with trace info
        prefix_parts = [f"{color}[{record.levelname}]{self.RESET}"]
        
        trace_id = trace_id_var.get()
        if trace_id:
            prefix_parts.append(f"[{trace_id[:8]}]")
        
        prefix = " ".join(prefix_parts)
        
        message = f"{timestamp} {prefix} {record.name}: {record.getMessage()}"
        
        if record.exc_info:
            message += "\n" + self.formatException(record.exc_info)
        
        return message


def setup_logging(
    service_name: str,
    level: str = "INFO",
    json_format: bool = True,
) -> logging.Logger:
    """
    Setup logging for a service.
    
    Args:
        service_name: Name of the service (used in logs)
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_format: Use JSON format (True for production, False for local dev)
        
    Returns:
        Configured logger instance
    """
    # Get root logger
    logger = logging.getLogger(service_name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Create handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, level.upper()))
    
    # Set formatter
    if json_format:
        handler.setFormatter(JSONFormatter(service_name))
    else:
        handler.setFormatter(ConsoleFormatter())
    
    logger.addHandler(handler)
    
    # Don't propagate to root logger
    logger.propagate = False
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a child logger with the given name.
    
    Args:
        name: Logger name (typically module name)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class LoggerAdapter(logging.LoggerAdapter):
    """
    Logger adapter that adds extra context to log messages.
    
    Usage:
        logger = LoggerAdapter(get_logger(__name__), {"user_id": "123"})
        logger.info("User action", extra_fields={"action": "login"})
    """
    
    def process(self, msg: str, kwargs: dict) -> tuple[str, dict]:
        """Process log message and add extra context."""
        extra = kwargs.get("extra", {})
        
        # Merge adapter context with message extra
        extra_fields = {**self.extra, **extra.get("extra_fields", {})}
        
        if extra_fields:
            extra["extra_fields"] = extra_fields
        
        kwargs["extra"] = extra
        return msg, kwargs


def set_trace_context(trace_id: str, request_id: Optional[str] = None) -> None:
    """
    Set trace context for the current request.
    
    Call this at the start of request handling to enable trace correlation.
    
    Args:
        trace_id: Trace ID from distributed tracing
        request_id: Optional request-specific ID
    """
    trace_id_var.set(trace_id)
    if request_id:
        request_id_var.set(request_id)


def clear_trace_context() -> None:
    """Clear trace context after request handling."""
    trace_id_var.set(None)
    request_id_var.set(None)
