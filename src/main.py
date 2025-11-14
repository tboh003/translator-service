"""
Main FastAPI application module.

Provides REST API endpoints for translation service with LibreTranslate compatibility.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.config import get_settings
from src.logger import log
from src.models import (
    TranslateRequest,
    TranslateResponse,
    LanguagesResponse,
    LanguageInfo,
)
from src.translator import get_translator


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    log.info("Starting translator service")
    settings = get_settings()

    # Initialize translator
    translator = get_translator()
    translator.initialize()

    log.info(f"Service ready on port {settings.port}")

    yield

    # Shutdown
    log.info("Shutting down translator service")


# Create FastAPI application
settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="English to Czech translation service compatible with LibreTranslate API",
    lifespan=lifespan,
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    log.error(f"Unhandled exception: {exc}")
    return JSONResponse(status_code=500, content={"error": str(exc)})


@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "source_language": settings.source_language,
        "target_language": settings.target_language,
    }


@app.get("/languages", response_model=LanguagesResponse)
async def get_languages():
    """
    Get supported languages (LibreTranslate compatible).

    Returns list of supported source and target languages.
    """
    return LanguagesResponse(
        languages=[
            LanguageInfo(code="en", name="English"),
            LanguageInfo(code="cs", name="Czech"),
        ]
    )


@app.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest):
    """
    Translate text from English to Czech (LibreTranslate compatible).

    Args:
        request: Translation request containing text and language codes

    Returns:
        Translation response with translated text

    Raises:
        HTTPException: If translation fails
    """
    try:
        log.info(
            f"Translation request received: source={request.source}, target={request.target}"
        )

        # Get translator instance
        translator = get_translator()

        if not translator.is_initialized():
            raise HTTPException(status_code=503, detail="Translator service not ready")

        # Perform translation
        translated_text = translator.translate(
            text=request.q, source=request.source, target=request.target
        )

        return TranslateResponse(translatedText=translated_text)

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise

    except ValueError as e:
        log.warning(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        log.error(f"Translation error: {e}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    translator = get_translator()

    if not translator.is_initialized():
        raise HTTPException(status_code=503, detail="Service not ready")

    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        workers=settings.workers,
        log_level=settings.log_level.lower(),
    )
