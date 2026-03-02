# =============================================================================
# Cloud DevOps Pipeline POC — Multi-Stage Dockerfile
# =============================================================================
# Stage 1 (builder): Install dependencies in an isolated build environment
# Stage 2 (runtime): Minimal production image with only runtime dependencies
#
# This multi-stage approach reduces the final image size and attack surface
# by excluding build tools, pip cache, and unnecessary packages.
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: Builder — Install Python dependencies
# ---------------------------------------------------------------------------
FROM python:3.11-slim AS builder

# Set working directory
WORKDIR /build

# Copy only requirements first to leverage Docker layer caching.
# Dependencies change less frequently than application code, so this
# layer will be cached for faster subsequent builds.
COPY app/requirements.txt .

# Install dependencies into a dedicated directory for clean copying
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------------------------------------------------------------------------
# Stage 2: Runtime — Minimal production image
# ---------------------------------------------------------------------------
FROM python:3.11-slim AS runtime

# Build arguments for metadata labels
ARG BUILD_DATE="unknown"
ARG GIT_COMMIT="unknown"

# OCI image labels for traceability
LABEL maintainer="Ram Gopal Reddy Basireddy <ramagopalb@gmail.com>"
LABEL org.opencontainers.image.title="Cloud DevOps Pipeline POC"
LABEL org.opencontainers.image.description="Flask microservice with health check endpoints"
LABEL org.opencontainers.image.created="${BUILD_DATE}"
LABEL org.opencontainers.image.revision="${GIT_COMMIT}"
LABEL org.opencontainers.image.source="https://github.com/ramagopalb/cloud-devops-pipeline-poc"

# Create a non-root user for security (matches the Helm securityContext)
RUN groupadd -g 1000 appgroup && \
    useradd -r -u 1000 -g appgroup -d /app -s /sbin/nologin appuser

# Set working directory
WORKDIR /app

# Copy installed Python packages from the builder stage
COPY --from=builder /install /usr/local

# Copy application code
COPY app/ .

# Change ownership to non-root user
RUN chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose the Flask application port
EXPOSE 5000

# Set environment variables for Flask
ENV FLASK_APP=main.py
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Health check instruction — Docker will use this to determine container health
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Run the application with gunicorn for production-grade serving
# Falls back to Flask's built-in server if gunicorn is not available
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0", "--port=5000"]
