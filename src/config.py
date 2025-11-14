"""
Configuration module for the translator service.

Contains all application settings and configuration parameters.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        protected_namespaces=("settings_",),
    )

    # API Configuration
    app_name: str = "Translator Service"
    app_version: str = "0.1.0"
    api_prefix: str = ""

    # Model Configuration
    model_name: str = "Helsinki-NLP/opus-mt-tc-big-en-ces_slk"
    model_cache_dir: str = "/app/models"

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 5000
    workers: int = 1

    # Translation Configuration
    source_language: str = "en"
    target_language: str = "cs"
    max_text_length: int = 5000

    # Logging Configuration
    log_level: str = "INFO"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
