"""
Translation service module.

Handles the ML model loading and translation logic using the
Helsinki-NLP/opus-mt-tc-big-en-ces_slk model.
"""

from transformers import MarianMTModel, MarianTokenizer
from typing import Optional
from src.config import get_settings
from src.logger import log


class TranslatorService:
    """Service for handling text translation using ML model."""

    def __init__(self):
        """Initialize the translator service."""
        self.settings = get_settings()
        self.model: Optional[MarianMTModel] = None
        self.tokenizer: Optional[MarianTokenizer] = None
        self._initialized = False

    def initialize(self):
        """Load the ML model and tokenizer."""
        if self._initialized:
            log.info("Translator service already initialized")
            return

        log.info(f"Loading model: {self.settings.model_name}")

        try:
            # Load tokenizer and model
            self.tokenizer = MarianTokenizer.from_pretrained(
                self.settings.model_name, cache_dir=self.settings.model_cache_dir
            )
            self.model = MarianMTModel.from_pretrained(
                self.settings.model_name, cache_dir=self.settings.model_cache_dir
            )

            self._initialized = True
            log.info("Model loaded successfully")

        except Exception as e:
            log.error(f"Failed to load model: {e}")
            raise RuntimeError(f"Failed to initialize translator service: {e}")

    def translate(self, text: str, source: str = "en", target: str = "cs") -> str:
        """
        Translate text from source language to target language.

        Args:
            text: Text to translate
            source: Source language code (default: "en")
            target: Target language code (default: "cs")

        Returns:
            Translated text

        Raises:
            RuntimeError: If service is not initialized
            ValueError: If text is too long or invalid
        """
        if not self._initialized:
            raise RuntimeError("Translator service not initialized")

        # Validate text length
        if len(text) > self.settings.max_text_length:
            raise ValueError(
                f"Text too long. Maximum length is {self.settings.max_text_length} characters"
            )

        log.info(f"Translating text from {source} to {target} (length: {len(text)})")

        try:
            # Tokenize input
            inputs = self.tokenizer(
                text, return_tensors="pt", padding=True, truncation=True
            )

            # Generate translation
            outputs = self.model.generate(**inputs)

            # Decode output
            translated = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            log.info("Translation completed successfully")
            return translated

        except Exception as e:
            log.error(f"Translation failed: {e}")
            raise RuntimeError(f"Translation failed: {e}")

    def is_initialized(self) -> bool:
        """Check if the service is initialized."""
        return self._initialized


# Global translator instance
_translator_instance: Optional[TranslatorService] = None


def get_translator() -> TranslatorService:
    """Get or create the global translator instance."""
    global _translator_instance

    if _translator_instance is None:
        _translator_instance = TranslatorService()

    return _translator_instance
