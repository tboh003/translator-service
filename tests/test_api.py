"""
Integration tests for the API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
from src.main import app


@pytest.fixture
def mock_translator():
    """Mock translator service for testing."""
    with patch("src.main.get_translator") as mock:
        translator = Mock()
        translator.is_initialized.return_value = True
        translator.translate.return_value = "Přeložený text"
        mock.return_value = translator
        yield translator


@pytest.fixture
def client(mock_translator):
    """Test client with mocked translator."""
    return TestClient(app)


class TestRootEndpoint:
    """Test cases for root endpoint."""

    def test_root_endpoint(self, client):
        """Test that root endpoint returns service info."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert data["source_language"] == "en"
        assert data["target_language"] == "cs"


class TestLanguagesEndpoint:
    """Test cases for languages endpoint."""

    def test_get_languages(self, client):
        """Test that languages endpoint returns supported languages."""
        response = client.get("/languages")

        assert response.status_code == 200
        data = response.json()
        assert "languages" in data
        assert len(data["languages"]) == 2

        codes = [lang["code"] for lang in data["languages"]]
        assert "en" in codes
        assert "cs" in codes


class TestTranslateEndpoint:
    """Test cases for translate endpoint."""

    def test_translate_success(self, client, mock_translator):
        """Test successful translation."""
        response = client.post(
            "/translate", json={"q": "Hello world", "source": "en", "target": "cs"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "translatedText" in data
        assert data["translatedText"] == "Přeložený text"

        mock_translator.translate.assert_called_once_with(
            text="Hello world", source="en", target="cs"
        )

    def test_translate_with_defaults(self, client, mock_translator):
        """Test translation with default language values."""
        response = client.post("/translate", json={"q": "Hello"})

        assert response.status_code == 200
        mock_translator.translate.assert_called_once()

    def test_translate_empty_text(self, client):
        """Test that empty text returns validation error."""
        response = client.post("/translate", json={"q": ""})

        assert response.status_code == 422

    def test_translate_invalid_source(self, client):
        """Test that invalid source language returns error."""
        response = client.post("/translate", json={"q": "Hello", "source": "fr"})

        assert response.status_code == 422

    def test_translate_invalid_target(self, client):
        """Test that invalid target language returns error."""
        response = client.post("/translate", json={"q": "Hello", "target": "de"})

        assert response.status_code == 422

    def test_translate_service_not_ready(self, client):
        """Test translation when service is not initialized."""
        with patch("src.main.get_translator") as mock:
            translator = Mock()
            translator.is_initialized.return_value = False
            mock.return_value = translator

            response = client.post("/translate", json={"q": "Hello"})

            assert response.status_code == 503

    def test_translate_service_error(self, client, mock_translator):
        """Test translation when service raises error."""
        mock_translator.translate.side_effect = Exception("Translation failed")

        response = client.post("/translate", json={"q": "Hello"})

        assert response.status_code == 500


class TestHealthEndpoint:
    """Test cases for health check endpoint."""

    def test_health_check_healthy(self, client, mock_translator):
        """Test health check when service is healthy."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_check_not_ready(self, client):
        """Test health check when service is not ready."""
        with patch("src.main.get_translator") as mock:
            translator = Mock()
            translator.is_initialized.return_value = False
            mock.return_value = translator

            response = client.get("/health")

            assert response.status_code == 503
