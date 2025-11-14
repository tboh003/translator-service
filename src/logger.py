"""
Logging configuration using loguru.

Provides structured logging for the entire application.
"""

import sys
from loguru import logger
from src.config import get_settings


def setup_logger():
    """Configure loguru logger with appropriate settings."""
    settings = get_settings()

    # Remove default logger
    logger.remove()

    # Add custom logger with formatting
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
    logger.add(
        sys.stdout,
        format=log_format,
        level=settings.log_level,
        colorize=True,
    )

    return logger


# Initialize logger
log = setup_logger()
