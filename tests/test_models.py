"""
Unit tests for data models.
"""

import pytest
from pydantic import ValidationError
from src.models import (
    TranslateRequest,
    TranslateResponse,
    LanguageInfo,
    LanguagesResponse,
    ErrorResponse,
)


class TestTranslateRequest:
    """Test cases for TranslateRequest model."""

    def test_valid_request(self):
        """Test valid translation request."""
        request = TranslateRequest(q="Hello world", source="en", target="cs")

        assert request.q == "Hello world"
        assert request.source == "en"
        assert request.target == "cs"
        assert request.format == "text"

    def test_default_values(self):
        """Test default values for optional fields."""
        request = TranslateRequest(q="Hello")

        assert request.source == "en"
        assert request.target == "cs"
        assert request.format == "text"
        assert request.api_key is None

    def test_empty_text_validation(self):
        """Test that empty text raises validation error."""
        with pytest.raises(ValidationError):
            TranslateRequest(q="")

        with pytest.raises(ValidationError):
            TranslateRequest(q="   ")

    def test_invalid_source_language(self):
        """Test that invalid source language raises error."""
        with pytest.raises(ValidationError):
            TranslateRequest(q="Hello", source="fr")

    def test_invalid_target_language(self):
        """Test that invalid target language raises error."""
        with pytest.raises(ValidationError):
            TranslateRequest(q="Hello", target="de")

    def test_target_language_normalization(self):
        """Test that 'cz' is normalized to 'cs'."""
        request = TranslateRequest(q="Hello", target="cz")
        assert request.target == "cs"


class TestTranslateResponse:
    """Test cases for TranslateResponse model."""

    def test_valid_response(self):
        """Test valid translation response."""
        response = TranslateResponse(translatedText="Ahoj světe")
        assert response.translatedText == "Ahoj světe"


class TestLanguageInfo:
    """Test cases for LanguageInfo model."""

    def test_valid_language_info(self):
        """Test valid language info."""
        info = LanguageInfo(code="en", name="English")
        assert info.code == "en"
        assert info.name == "English"


class TestLanguagesResponse:
    """Test cases for LanguagesResponse model."""

    def test_valid_languages_response(self):
        """Test valid languages response."""
        response = LanguagesResponse(
            languages=[
                LanguageInfo(code="en", name="English"),
                LanguageInfo(code="cs", name="Czech"),
            ]
        )
        assert len(response.languages) == 2
        assert response.languages[0].code == "en"
        assert response.languages[1].code == "cs"


class TestErrorResponse:
    """Test cases for ErrorResponse model."""

    def test_valid_error_response(self):
        """Test valid error response."""
        response = ErrorResponse(error="Translation failed")
        assert response.error == "Translation failed"
