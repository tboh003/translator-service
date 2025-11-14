# GitHub Copilot Instructions for Translator Service

## Project Overview

This is a **Translator Service** that provides REST API for translating text from English to Czech. It serves as a drop-in replacement for LibreTranslate API, focusing specifically on English-to-Czech translation.

### Purpose
- Provide fast, accurate English-to-Czech translation via REST API
- LibreTranslate-compatible API for easy integration
- Containerized deployment with pre-loaded ML model
- Designed for production use with proper error handling and logging

## Technical Stack

### Core Technologies
- **Language**: Python 3.12
- **Framework**: FastAPI (latest version, currently 0.115.0)
- **ML Model**: Helsinki-NLP/opus-mt-tc-big-en-ces_slk from HuggingFace
- **ML Library**: Transformers with PyTorch backend
- **Logging**: Loguru for structured logging
- **Configuration**: Pydantic Settings for environment-based config

### Dependencies
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `transformers` - ML model handling
- `torch` - PyTorch for model inference
- `sentencepiece` - Tokenization
- `pydantic` & `pydantic-settings` - Data validation and settings
- `loguru` - Logging

## Project Structure

```
translator-service/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration and settings
│   ├── logger.py             # Logging configuration
│   ├── models.py             # Pydantic models for API
│   ├── translator.py         # ML model service layer
│   └── main.py               # FastAPI application
├── tests/
│   ├── __init__.py           # Test package init
│   ├── conftest.py           # Pytest configuration
│   ├── test_models.py        # Model validation tests
│   ├── test_translator.py   # Translator service tests
│   └── test_api.py           # API integration tests
├── .github/
│   ├── workflows/
│   │   ├── ci-cd.yml        # Main CI/CD pipeline
│   │   └── release.yml      # Release workflow
│   └── copilot-instructions.md
├── Dockerfile                # Multi-stage Docker build
├── docker-compose.yml        # Local development setup
├── requirements.txt          # Production dependencies
├── requirements-dev.txt      # Development dependencies
├── .env.example             # Environment variables template
├── .gitignore               # Git ignore rules
└── README.md                # Project documentation
```

## Architecture & Design Principles

### Clean Code Principles Applied
1. **Separation of Concerns**: Each module has a single responsibility
   - `config.py`: Configuration management
   - `models.py`: Data validation
   - `translator.py`: ML model logic
   - `main.py`: API routing and handling

2. **Dependency Injection**: Settings and translator service use singleton pattern with factory functions

3. **Type Safety**: Full type hints throughout the codebase

4. **Error Handling**: Proper exception handling with meaningful error messages

5. **Logging**: Structured logging at appropriate levels

### Key Design Patterns
- **Singleton Pattern**: TranslatorService instance is shared across requests
- **Factory Pattern**: `get_translator()` and `get_settings()` functions
- **Configuration Management**: Pydantic Settings with .env support
- **Dependency Injection**: FastAPI's built-in DI for settings and services

## API Specification

### LibreTranslate Compatibility

The service implements LibreTranslate API endpoints with focus on English-to-Czech translation:

#### POST /translate
**Request Body:**
```json
{
  "q": "Text to translate",
  "source": "en",
  "target": "cs",
  "format": "text",
  "api_key": "optional"
}
```

**Response:**
```json
{
  "translatedText": "Přeložený text"
}
```

#### GET /languages
Returns supported languages (en, cs).

#### GET /health
Health check endpoint.

#### GET /
Service information endpoint.

### Language Support
- **Source Language**: English (en) only
- **Target Language**: Czech (cs/cz) only
- Future extension point: Add more language pairs by modifying validators in `models.py`

## ML Model Details

### Model Information
- **Model**: Helsinki-NLP/opus-mt-tc-big-en-ces_slk
- **Type**: MarianMT (Marian Neural Machine Translation)
- **Source**: HuggingFace Model Hub
- **Task**: Translation from English to Czech/Slovak
- **License**: Apache 2.0

### Model Loading Strategy
- Model is downloaded during Docker image build (not at runtime)
- Cached in `/app/models` directory within the container
- Loaded once at application startup in the lifespan handler
- Singleton pattern ensures single model instance across requests

### Performance Considerations
- First request after startup may be slower (model warm-up)
- Subsequent requests are fast due to model caching
- Text length limited to 5000 characters (configurable)
- Single worker recommended due to model memory footprint

## Docker & Deployment

### Dockerfile Strategy
- **Multi-stage build**: Separate model download from application runtime
- **Stage 1**: Download model using transformers library
- **Stage 2**: Copy model and run application
- **Benefits**: Faster rebuilds, smaller final image, pre-loaded model

### Docker Compose
- Single service configuration for local development
- Port 5000 exposed
- Health checks configured
- Restart policy: unless-stopped

### Container Registry
- Images published to GitHub Container Registry (ghcr.io)
- Automatic tagging strategy:
  - `latest` on main branch commits
  - `v1.2.3` on git tags
  - Branch names on branch pushes

## CI/CD Pipeline

### Workflows

#### ci-cd.yml (Main Pipeline)
- **Triggers**: Push to main/develop, pull requests
- **Jobs**:
  1. Test: Linting, unit tests, coverage
  2. Build and Push: Docker image build and publish
- **Registry**: GitHub Container Registry
- **Caching**: Docker layer caching enabled

#### release.yml (Release Pipeline)
- **Triggers**: Git tags matching `v*.*.*`
- **Jobs**:
  1. Build and publish multi-tagged images
  2. Create GitHub Release with notes
- **Tags Created**: version, major.minor, major, latest

## Testing Strategy

### Test Types
1. **Unit Tests**: 
   - `test_models.py`: Pydantic model validation
   - `test_translator.py`: Translation service logic
   
2. **Integration Tests**:
   - `test_api.py`: API endpoints with mocked translator

### Test Coverage
- Aim for >80% code coverage
- Mock external dependencies (ML model)
- Test error scenarios and edge cases

### Running Tests
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

## Configuration

### Environment Variables
All configuration via environment variables (see `.env.example`):
- `MODEL_NAME`: HuggingFace model identifier
- `MODEL_CACHE_DIR`: Directory for cached model
- `PORT`: Server port (default: 5000)
- `LOG_LEVEL`: Logging level (INFO, DEBUG, WARNING, ERROR)
- `MAX_TEXT_LENGTH`: Maximum text length for translation

### Settings Management
- Managed by `src/config.py`
- Uses Pydantic Settings for validation
- Supports .env file and environment variables
- Singleton pattern with `@lru_cache()`

## Development Guidelines

### Adding New Features

#### Adding New Language Pairs
1. Update model in `config.py` to multi-language model
2. Modify validators in `src/models.py` to accept new language codes
3. Update `get_languages()` endpoint in `src/main.py`
4. Add tests for new language pairs

#### Adding New Endpoints
1. Define Pydantic models in `src/models.py`
2. Add endpoint handler in `src/main.py`
3. Add integration tests in `tests/test_api.py`
4. Update API documentation

#### Extending Translation Features
1. Modify `TranslatorService` in `src/translator.py`
2. Add configuration options in `src/config.py`
3. Add unit tests in `tests/test_translator.py`

### Code Style
- **Formatter**: Black (line length: 100)
- **Linter**: Flake8 with exceptions for Black compatibility
- **Type Checker**: MyPy (recommended but not enforced)
- **Docstrings**: Google style docstrings

### Logging Best Practices
- Use structured logging with loguru
- Log levels:
  - INFO: Normal operations, request handling
  - WARNING: Validation errors, recoverable issues
  - ERROR: Translation failures, system errors
  - DEBUG: Detailed debugging information

## Common Tasks

### Local Development
```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run locally (without Docker)
python src/main.py

# Run with Docker
docker-compose up --build
```

### Testing Locally
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=term --cov-report=html
```

### Building Docker Image
```bash
# Build image
docker build -t translator-service:local .

# Run container
docker run -p 5000:5000 translator-service:local
```

### Making a Release
1. Update version in `src/__init__.py` and `src/config.py`
2. Commit changes: `git commit -am "Bump version to X.Y.Z"`
3. Create and push tag: `git tag vX.Y.Z && git push origin vX.Y.Z`
4. GitHub Actions will automatically build and publish

## Troubleshooting

### Common Issues

1. **Model Download Fails**
   - Check internet connectivity during Docker build
   - Verify HuggingFace model name is correct
   - Try clearing Docker build cache

2. **Out of Memory**
   - Model is large (~1.5GB)
   - Increase Docker memory allocation
   - Consider using smaller model variant

3. **Slow Translation**
   - First request is slower (model warm-up)
   - Consider adding GPU support for faster inference
   - Check if multiple workers are causing memory issues

4. **Import Errors**
   - Ensure all dependencies are installed
   - Verify Python version is 3.12
   - Check virtual environment activation

## Future Enhancements

### Potential Improvements
- [ ] Add GPU support for faster inference
- [ ] Implement batch translation endpoint
- [ ] Add support for more language pairs
- [ ] Implement request rate limiting
- [ ] Add API key authentication
- [ ] Implement translation caching
- [ ] Add metrics and monitoring (Prometheus)
- [ ] Support for HTML format translation
- [ ] Add translation quality feedback endpoint

### Scaling Considerations
- Use horizontal scaling with load balancer
- Consider model serving framework (TorchServe, TensorFlow Serving)
- Implement distributed caching (Redis)
- Add message queue for async translations

## Resources

### Documentation Links
- [LibreTranslate API Spec](https://libretranslate.com/spec)
- [Helsinki-NLP Model](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-ces_slk)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Transformers Documentation](https://huggingface.co/docs/transformers/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Loguru Documentation](https://loguru.readthedocs.io/)

### Related Projects
- LibreTranslate: Open-source translation API
- Opus-MT: Open neural machine translation models
- MarianNMT: Fast neural machine translation framework
