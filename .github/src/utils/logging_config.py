"""Centralized logging configuration for application."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from datetime import datetime
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support for console output."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        """Format log record with colors."""
        # Add color to level name
        if hasattr(sys.stdout, 'isatty') and sys.stdout.isatty():
            levelname = record.levelname
            if levelname in self.COLORS:
                record.levelname = f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
        
        return super().format(record)


def setup_logging(
    log_dir: Optional[Path] = None,
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
    max_bytes: int = 10 * 1024 * 1024,  # 10 MB
    backup_count: int = 5
):
    """
    Configure application-wide logging.
    
    Args:
        log_dir: Directory for log files (default: ./logs)
        console_level: Logging level for console output
        file_level: Logging level for file output
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup files to keep
    """
    # Determine log directory
    if log_dir is None:
        log_dir = Path(__file__).resolve().parents[3] / "logs"
    
    log_dir.mkdir(exist_ok=True)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = ColoredFormatter(
        fmt='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_handler.setFormatter(console_formatter)
    
    # Main application log file (rotating)
    app_log_file = log_dir / "app.log"
    app_file_handler = RotatingFileHandler(
        app_log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    app_file_handler.setLevel(file_level)
    app_file_handler.setFormatter(detailed_formatter)
    
    # Error log file (rotating) - only errors and critical
    error_log_file = log_dir / "errors.log"
    error_file_handler = RotatingFileHandler(
        error_log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    error_file_handler.setLevel(logging.ERROR)
    error_file_handler.setFormatter(detailed_formatter)
    
    # Daily log file (rotating by date)
    daily_log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
    daily_file_handler = TimedRotatingFileHandler(
        log_dir / "app_daily.log",
        when='midnight',
        interval=1,
        backupCount=30,  # Keep 30 days
        encoding='utf-8'
    )
    daily_file_handler.setLevel(logging.INFO)
    daily_file_handler.setFormatter(detailed_formatter)
    daily_file_handler.suffix = "%Y%m%d"
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Add handlers
    root_logger.addHandler(console_handler)
    root_logger.addHandler(app_file_handler)
    root_logger.addHandler(error_file_handler)
    root_logger.addHandler(daily_file_handler)
    
    # Reduce noise from SQLAlchemy
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.pool').setLevel(logging.WARNING)
    
    # Log startup message
    root_logger.info("="*80)
    root_logger.info(f"Application - Logging initialized")
    root_logger.info(f"Log directory: {log_dir}")
    root_logger.info(f"Console level: {logging.getLevelName(console_level)}")
    root_logger.info(f"File level: {logging.getLevelName(file_level)}")
    root_logger.info("="*80)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a module.
    
    Args:
        name: Name of the logger (typically __name__)
        
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


class LoggerContext:
    """Context manager for temporary log level changes."""
    
    def __init__(self, logger: logging.Logger, level: int):
        """
        Initialize context manager.
        
        Args:
            logger: Logger to modify
            level: Temporary log level
        """
        self.logger = logger
        self.new_level = level
        self.old_level = logger.level
    
    def __enter__(self):
        """Enter context and set new level."""
        self.logger.setLevel(self.new_level)
        return self.logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and restore old level."""
        self.logger.setLevel(self.old_level)


def log_exception(logger: logging.Logger, exc_info=True):
    """
    Decorator to log exceptions from functions.
    
    Args:
        logger: Logger to use
        exc_info: Include exception info in log
        
    Example:
        @log_exception(logger)
        def my_function():
            # Function that might raise exception
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    f"Exception in {func.__name__}: {str(e)}",
                    exc_info=exc_info
                )
                raise
        return wrapper
    return decorator


def log_entry_exit(logger: logging.Logger, level: int = logging.DEBUG):
    """
    Decorator to log function entry and exit.
    
    Args:
        logger: Logger to use
        level: Log level to use
        
    Example:
        @log_entry_exit(logger)
        def my_function(arg1, arg2):
            # Function code
            return result
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.log(level, f"Entering {func.__name__} with args={args}, kwargs={kwargs}")
            try:
                result = func(*args, **kwargs)
                logger.log(level, f"Exiting {func.__name__} with result={result}")
                return result
            except Exception as e:
                logger.log(level, f"Exception in {func.__name__}: {str(e)}")
                raise
        return wrapper
    return decorator


# Performance tracking
class PerformanceLogger:
    """Helper class for logging performance metrics."""
    
    def __init__(self, logger: logging.Logger, operation: str, threshold_ms: float = 1000.0):
        """
        Initialize performance logger.
        
        Args:
            logger: Logger to use
            operation: Operation being tracked
            threshold_ms: Log warning if operation exceeds this (milliseconds)
        """
        self.logger = logger
        self.operation = operation
        self.threshold_ms = threshold_ms
        self.start_time = None
    
    def __enter__(self):
        """Start timing."""
        from time import perf_counter
        self.start_time = perf_counter()
        self.logger.debug(f"Starting: {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End timing and log."""
        from time import perf_counter
        duration_ms = (perf_counter() - self.start_time) * 1000
        
        if duration_ms > self.threshold_ms:
            self.logger.warning(
                f"SLOW OPERATION: {self.operation} took {duration_ms:.2f}ms "
                f"(threshold: {self.threshold_ms}ms)"
            )
        else:
            self.logger.debug(f"Completed: {self.operation} in {duration_ms:.2f}ms")


# Example usage
if __name__ == "__main__":
    # Setup logging
    setup_logging(console_level=logging.DEBUG)
    
    # Get logger
    logger = get_logger(__name__)
    
    # Test different log levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
    
    # Test performance logging
    with PerformanceLogger(logger, "Test operation", threshold_ms=100):
        import time
        time.sleep(0.15)  # Simulate slow operation
    
    # Test exception logging
    @log_exception(logger)
    def test_function():
        raise ValueError("Test exception")
    
    try:
        test_function()
    except ValueError:
        pass
