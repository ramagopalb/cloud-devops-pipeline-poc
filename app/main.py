"""
Cloud DevOps Pipeline POC — Flask Application
==============================================

A lightweight Flask microservice that provides health check and readiness
endpoints for Kubernetes liveness and readiness probes, along with a root
endpoint returning application metadata.

Endpoints:
    GET /        — Application info and metadata
    GET /health  — Liveness probe (is the process running?)
    GET /ready   — Readiness probe (is the app ready to serve traffic?)

Environment Variables:
    FLASK_ENV    — Application environment (default: production)
    POD_NAME     — Kubernetes pod name (injected by Deployment spec)
    POD_NAMESPACE — Kubernetes namespace (injected by Deployment spec)
"""

import os
import time
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify

# =============================================================================
# Application Factory
# =============================================================================

app = Flask(__name__)

# Application start time — used for uptime calculation
APP_START_TIME = time.time()

# Version information
APP_VERSION = "1.0.0"
APP_NAME = "cloud-devops-pipeline-poc"


# =============================================================================
# Routes
# =============================================================================

@app.route("/")
def index():
    """
    Root endpoint — returns application metadata.
    Useful for service discovery and debugging.
    """
    uptime_seconds = time.time() - APP_START_TIME

    return jsonify({
        "application": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
        "environment": os.getenv("FLASK_ENV", "production"),
        "hostname": socket.gethostname(),
        "pod_name": os.getenv("POD_NAME", "unknown"),
        "pod_namespace": os.getenv("POD_NAMESPACE", "unknown"),
        "uptime_seconds": round(uptime_seconds, 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "Cloud DevOps Pipeline POC — AWS EKS + Helm + Terraform"
    }), 200


@app.route("/health")
def health():
    """
    Liveness probe endpoint.

    Returns HTTP 200 if the application process is alive and responsive.
    Kubernetes uses this to determine whether to restart the container.

    A failed liveness probe triggers a container restart, so this check
    should be lightweight and only verify the process is running.
    """
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": round(time.time() - APP_START_TIME, 2),
        "checks": {
            "process": "ok",
            "memory": "ok"
        }
    }), 200


@app.route("/ready")
def ready():
    """
    Readiness probe endpoint.

    Returns HTTP 200 if the application is ready to accept traffic.
    Kubernetes uses this to determine whether to route traffic to this pod.

    A failed readiness probe removes the pod from the Service's endpoint
    list (no traffic routed) but does NOT restart the container.

    In a production application, this would check:
      - Database connectivity
      - Cache availability
      - Downstream service health
      - Configuration loaded successfully
    """
    # Simulate readiness checks (all passing in this POC)
    checks = {
        "application": "ok",
        "configuration": "ok",
        "dependencies": "ok"
    }

    # Determine overall readiness
    all_ready = all(v == "ok" for v in checks.values())

    if all_ready:
        return jsonify({
            "status": "ready",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "checks": checks
        }), 200
    else:
        return jsonify({
            "status": "not_ready",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "checks": checks
        }), 503


@app.route("/metrics")
def metrics():
    """
    Basic metrics endpoint for Prometheus scraping.
    In production, use the prometheus_flask_instrumentator library
    for comprehensive metrics collection.
    """
    uptime = time.time() - APP_START_TIME

    # Return metrics in Prometheus text exposition format
    metrics_output = (
        f'# HELP app_uptime_seconds Application uptime in seconds\n'
        f'# TYPE app_uptime_seconds gauge\n'
        f'app_uptime_seconds {uptime:.2f}\n'
        f'\n'
        f'# HELP app_info Application version information\n'
        f'# TYPE app_info gauge\n'
        f'app_info{{version="{APP_VERSION}",app="{APP_NAME}"}} 1\n'
    )

    return metrics_output, 200, {"Content-Type": "text/plain; charset=utf-8"}


# =============================================================================
# Error Handlers
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors with a JSON response."""
    return jsonify({
        "error": "not_found",
        "message": "The requested resource was not found.",
        "status_code": 404
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors with a JSON response."""
    return jsonify({
        "error": "internal_server_error",
        "message": "An unexpected error occurred.",
        "status_code": 500
    }), 500


# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    # Run the Flask development server
    # In production, use gunicorn or the CMD in the Dockerfile
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_ENV", "production") == "development"

    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug
    )
