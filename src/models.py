"""
Data models for API requests and responses.

Defines the structure of data exchanged through the API,
ensuring compatibility with LibreTranslate API specification.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional


class TranslateRequest(BaseModel):
    """Request model for translation endpoint (LibreTranslate compatible)."""

    q: str = Field(..., description="Text to translate")
    source: str = Field(default="en", description="Source language code")
    target: str = Field(default="cs", description="Target language code")
    format: str = Field(default="text", description="Format of the text (text or html)")
    api_key: Optional[str] = Field(
        default=None, description="API key (optional, not used)"
    )

    @field_validator("q")
    @classmethod
    def validate_text(cls, v: str) -> str:
        """Validate that text is not empty."""
        if not v or not v.strip():
            raise ValueError("Text to translate cannot be empty")
        return v

    @field_validator("source")
    @classmethod
    def validate_source(cls, v: str) -> str:
        """Validate source language."""
        if v != "en":
            raise ValueError("Only English (en) is supported as source language")
        return v

    @field_validator("target")
    @classmethod
    def validate_target(cls, v: str) -> str:
        """Validate target language."""
        if v not in ["cs", "cz"]:
            raise ValueError("Only Czech (cs/cz) is supported as target language")
        return "cs"  # Normalize to 'cs'


class TranslateResponse(BaseModel):
    """Response model for translation endpoint (LibreTranslate compatible)."""

    translatedText: str = Field(..., description="Translated text")


class LanguageInfo(BaseModel):
    """Language information model."""

    code: str = Field(..., description="Language code")
    name: str = Field(..., description="Language name")


class LanguagesResponse(BaseModel):
    """Response model for languages endpoint."""

    languages: list[LanguageInfo] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
