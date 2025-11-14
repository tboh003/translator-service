# Translator Service

English to Czech translation service with LibreTranslate-compatible REST API.

[![CI/CD Pipeline](https://github.com/tboh003/translator-service/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/tboh003/translator-service/actions/workflows/ci-cd.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009688.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

This is a containerized translation service that provides a REST API for translating text from English to Czech. It uses the [Helsinki-NLP/opus-mt-tc-big-en-ces_slk](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-ces_slk) machine learning model and is designed as a drop-in replacement for LibreTranslate API.

### Key Features

- 🚀 **Fast Translation**: Pre-loaded ML model in Docker image for quick startup
- 🔄 **LibreTranslate Compatible**: Drop-in replacement for LibreTranslate API
- 🐳 **Containerized**: Ready-to-deploy Docker image with all dependencies
- 📝 **Clean Code**: Well-structured, maintainable Python codebase
- ✅ **Tested**: Comprehensive unit and integration tests
- 📊 **Monitored**: Structured logging with Loguru
- 🔧 **Configurable**: Environment-based configuration

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Clone the repository
git clone https://github.com/tboh003/translator-service.git
cd translator-service

# Start the service
docker-compose up
```

The service will be available at `http://localhost:5000`.

### Using Docker

```bash
# Pull from GitHub Container Registry
docker pull ghcr.io/tboh003/translator-service:latest

# Run the container
docker run -p 5000:5000 ghcr.io/tboh003/translator-service:latest
```

### Local Development

```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run the application
python src/main.py
```

## API Documentation

### Translate Text

Translate text from English to Czech.

**Endpoint:** `POST /translate`

**Request Body:**
```json
{
  "q": "Hello, how are you?",
  "source": "en",
  "target": "cs",
  "format": "text"
}
```

**Response:**
```json
{
  "translatedText": "Ahoj, jak se máš?"
}
```

**cURL Example:**
```bash
curl -X POST "http://localhost:5000/translate" \
  -H "Content-Type: application/json" \
  -d '{"q": "Hello world", "source": "en", "target": "cs"}'
```

### Get Supported Languages

Get a list of supported languages.

**Endpoint:** `GET /languages`

**Response:**
```json
{
  "languages": [
    {"code": "en", "name": "English"},
    {"code": "cs", "name": "Czech"}
  ]
}
```

### Health Check

Check if the service is ready.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy"
}
```

### Service Information

Get service information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "name": "Translator Service",
  "version": "0.1.0",
  "source_language": "en",
  "target_language": "cs"
}
```

## Interactive API Documentation

Once the service is running, you can access:

- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc

## Project Structure

```
translator-service/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration management
│   ├── logger.py             # Logging setup
│   ├── models.py             # Pydantic data models
│   ├── translator.py         # ML model service
│   └── main.py               # FastAPI application
├── tests/
│   ├── test_models.py        # Model validation tests
│   ├── test_translator.py   # Service logic tests
│   └── test_api.py           # API integration tests
├── .github/
│   ├── workflows/            # CI/CD pipelines
│   └── copilot-instructions.md
├── Dockerfile                # Container definition
├── docker-compose.yml        # Local orchestration
├── requirements.txt          # Production dependencies
└── requirements-dev.txt      # Development dependencies
```

## Configuration

Configuration is managed through environment variables. Copy `.env.example` to `.env` and adjust values:

```bash
# Server Configuration
PORT=5000
HOST=0.0.0.0
WORKERS=1

# Model Configuration
MODEL_NAME=Helsinki-NLP/opus-mt-tc-big-en-ces_slk
MODEL_CACHE_DIR=/app/models
MAX_TEXT_LENGTH=5000

# Logging
LOG_LEVEL=INFO
```

## Development

### Running Tests

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Open coverage report
open htmlcov/index.html
```

### Code Quality

```bash
# Format code
black src tests

# Lint code
flake8 src tests --max-line-length=100

# Type checking
mypy src
```

### Building Docker Image

```bash
# Build the image
docker build -t translator-service:local .

# Run the container
docker run -p 5000:5000 translator-service:local
```

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment:

### Automated Workflows

1. **CI/CD Pipeline** (`.github/workflows/ci-cd.yml`)
   - Runs on every push and pull request
   - Executes tests with coverage
   - Builds and pushes Docker images to GitHub Container Registry
   - Tags images with branch names and `latest` for main branch

2. **Release Pipeline** (`.github/workflows/release.yml`)
   - Triggers on git tags matching `v*.*.*`
   - Publishes versioned Docker images
   - Creates GitHub releases with notes

### Making a Release

```bash
# Update version in source files
# Commit changes
git commit -am "Bump version to 1.0.0"

# Create and push tag
git tag v1.0.0
git push origin v1.0.0
```

The release workflow will automatically:
- Build and publish Docker images with tags: `v1.0.0`, `1.0`, `1`, `latest`
- Create a GitHub release with auto-generated notes

## Technical Details

### ML Model

- **Model**: Helsinki-NLP/opus-mt-tc-big-en-ces_slk
- **Framework**: MarianMT (Marian Neural Machine Translation)
- **Backend**: PyTorch
- **Size**: ~1.5GB
- **License**: Apache 2.0

The model is downloaded during Docker image build and cached in the container, ensuring fast startup times.

### Architecture

- **Framework**: FastAPI for high-performance async API
- **Server**: Uvicorn ASGI server
- **Validation**: Pydantic for request/response validation
- **Logging**: Loguru for structured logging
- **Configuration**: Pydantic Settings with .env support
- **Containerization**: Multi-stage Docker build

### Performance Considerations

- Model is loaded once at startup (singleton pattern)
- First request may be slower due to model warm-up
- Single worker recommended due to model memory footprint
- Text length limited to 5000 characters (configurable)

## Deployment

### Docker Compose (Production)

```yaml
version: '3.8'
services:
  translator:
    image: ghcr.io/tboh003/translator-service:latest
    ports:
      - "5000:5000"
    environment:
      - LOG_LEVEL=INFO
    restart: unless-stopped
```

### Kubernetes

Example deployment manifest:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: translator-service
spec:
  replicas: 2
  selector:
    matchLabels:
      app: translator-service
  template:
    metadata:
      labels:
        app: translator-service
    spec:
      containers:
      - name: translator
        image: ghcr.io/tboh003/translator-service:latest
        ports:
        - containerPort: 5000
        resources:
          limits:
            memory: "2Gi"
          requests:
            memory: "1.5Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 60
          periodSeconds: 30
```

## Troubleshooting

### Common Issues

**Issue**: Model download fails during Docker build
- **Solution**: Check internet connectivity and HuggingFace availability

**Issue**: Out of memory errors
- **Solution**: Increase Docker memory allocation (requires ~2GB)

**Issue**: Slow first translation
- **Solution**: This is normal - model needs to warm up on first request

**Issue**: Container fails health check
- **Solution**: Wait 60 seconds for model initialization

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest tests/ -v`)
5. Format code (`black src tests`)
6. Commit changes (`git commit -am 'Add amazing feature'`)
7. Push to branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Add tests for new features
- Update documentation
- Use type hints
- Write descriptive commit messages

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Helsinki-NLP](https://huggingface.co/Helsinki-NLP) for the translation model
- [LibreTranslate](https://libretranslate.com/) for API specification inspiration
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [HuggingFace](https://huggingface.co/) for the Transformers library

## Support

For issues, questions, or contributions:

- **Issues**: [GitHub Issues](https://github.com/tboh003/translator-service/issues)
- **Discussions**: [GitHub Discussions](https://github.com/tboh003/translator-service/discussions)

## Roadmap

- [ ] Add GPU support for faster inference
- [ ] Implement batch translation endpoint
- [ ] Add more language pairs
- [ ] Add request rate limiting
- [ ] Implement translation caching
- [ ] Add metrics and monitoring (Prometheus)
- [ ] Support HTML format translation
- [ ] Add API key authentication

---

**Made with ❤️ using FastAPI and transformers**
