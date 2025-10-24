"""
Logging configuration for Smart Agriculture Yield Predictor
"""
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
import json
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add custom fields
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        if hasattr(record, "duration_ms"):
            log_data["duration_ms"] = record.duration_ms
        
        return json.dumps(log_data)


def setup_logging(
    log_level=logging.INFO,
    log_dir="logs",
    log_file="app.log",
    max_bytes=10485760,  # 10MB
    backup_count=5,
    json_format=False
):
    """
    Set up logging configuration
    
    Args:
        log_level: Logging level
        log_dir: Directory for log files
        log_file: Log file name
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup files to keep
        json_format: Use JSON formatter for structured logging
    """
    # Create logs directory
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # Create formatters
    if json_format:
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_path / log_file,
        maxBytes=max_bytes,
        backupCount=backup_count
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Suppress noisy loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    
    return root_logger


def get_logger(name):
    """Get logger instance"""
    return logging.getLogger(name)


# Convenience functions for common log patterns
def log_model_prediction(logger, farm_id, plot_id, prediction, duration_ms):
    """Log model prediction"""
    logger.info(
        f"Model prediction complete",
        extra={
            "farm_id": farm_id,
            "plot_id": plot_id,
            "predicted_yield": prediction,
            "duration_ms": duration_ms
        }
    )


def log_api_request(logger, method, path, status_code, duration_ms):
    """Log API request"""
    logger.info(
        f"{method} {path} - {status_code}",
        extra={
            "method": method,
            "path": path,
            "status_code": status_code,
            "duration_ms": duration_ms
        }
    )


def log_error_with_context(logger, error, context):
    """Log error with additional context"""
    logger.error(
        f"Error: {str(error)}",
        extra=context,
        exc_info=True
    )
