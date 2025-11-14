"""
Unit tests for the translator service module.
"""

import pytest
from unittest.mock import Mock, patch
from src.translator import TranslatorService, get_translator


class TestTranslatorService:
    """Test cases for TranslatorService class."""

    def test_initialization(self):
        """Test that service initializes correctly."""
        service = TranslatorService()
        assert service.model is None
        assert service.tokenizer is None
        assert not service.is_initialized()

    @patch("src.translator.MarianTokenizer")
    @patch("src.translator.MarianMTModel")
    def test_initialize_success(self, mock_model, mock_tokenizer):
        """Test successful model initialization."""
        service = TranslatorService()

        mock_tokenizer.from_pretrained.return_value = Mock()
        mock_model.from_pretrained.return_value = Mock()

        service.initialize()

        assert service.is_initialized()
        assert mock_tokenizer.from_pretrained.called
        assert mock_model.from_pretrained.called

    @patch("src.translator.MarianTokenizer")
    @patch("src.translator.MarianMTModel")
    def test_initialize_failure(self, mock_model, mock_tokenizer):
        """Test initialization failure handling."""
        service = TranslatorService()

        mock_tokenizer.from_pretrained.side_effect = Exception("Model not found")

        with pytest.raises(RuntimeError):
            service.initialize()

    @patch("src.translator.MarianTokenizer")
    @patch("src.translator.MarianMTModel")
    def test_translate_success(self, mock_model_class, mock_tokenizer_class):
        """Test successful translation."""
        service = TranslatorService()

        # Setup mocks
        mock_tokenizer = Mock()
        mock_model = Mock()

        mock_tokenizer_class.from_pretrained.return_value = mock_tokenizer
        mock_model_class.from_pretrained.return_value = mock_model

        mock_tokenizer.return_value = {"input_ids": [[1, 2, 3]]}
        mock_model.generate.return_value = [[4, 5, 6]]
        mock_tokenizer.decode.return_value = "Přeložený text"

        service.initialize()
        result = service.translate("Hello world", "en", "cs")

        assert result == "Přeložený text"
        assert mock_tokenizer.called
        assert mock_model.generate.called
        assert mock_tokenizer.decode.called

    def test_translate_not_initialized(self):
        """Test translation fails when service not initialized."""
        service = TranslatorService()

        with pytest.raises(RuntimeError, match="not initialized"):
            service.translate("Hello", "en", "cs")

    @patch("src.translator.MarianTokenizer")
    @patch("src.translator.MarianMTModel")
    def test_translate_text_too_long(self, mock_model_class, mock_tokenizer_class):
        """Test translation fails when text is too long."""
        service = TranslatorService()

        mock_tokenizer_class.from_pretrained.return_value = Mock()
        mock_model_class.from_pretrained.return_value = Mock()

        service.initialize()

        long_text = "a" * 10000  # Exceeds max length

        with pytest.raises(ValueError, match="Text too long"):
            service.translate(long_text, "en", "cs")

    def test_get_translator_singleton(self):
        """Test that get_translator returns the same instance."""
        translator1 = get_translator()
        translator2 = get_translator()

        assert translator1 is translator2
