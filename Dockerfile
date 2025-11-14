# Multi-stage Dockerfile for Translator Service
# Stage 1: Download the ML model
FROM python:3.12-slim AS model-downloader

# Set working directory
WORKDIR /models

# Install dependencies needed for downloading
RUN pip install --no-cache-dir transformers==4.45.2 torch==2.5.0 sentencepiece==0.2.0

# Download the model (this will be cached in the image)
RUN python -c "from transformers import MarianMTModel, MarianTokenizer; \
    model_name = 'Helsinki-NLP/opus-mt-tc-big-en-ces_slk'; \
    print('Downloading model...'); \
    MarianTokenizer.from_pretrained(model_name, cache_dir='/models'); \
    MarianMTModel.from_pretrained(model_name, cache_dir='/models'); \
    print('Model downloaded successfully')"

# Stage 2: Build the application
FROM python:3.12-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create app user
RUN useradd -m -u 1000 appuser

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the downloaded model from the first stage
COPY --from=model-downloader /models /app/models

# Copy application code
COPY src/ /app/src/

# Change ownership to app user
RUN chown -R appuser:appuser /app

# Switch to app user
USER appuser

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "5000"]
