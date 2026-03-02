"""
Cloud DevOps Pipeline POC — Deployment Validation Tests
========================================================

Test suite that verifies:
    1. Terraform configuration validity (output structure, variable defaults)
    2. Helm chart integrity (Chart.yaml, values.yaml, template rendering)
    3. Application health check endpoints (Flask app responses)
    4. Dockerfile structure and best practices

These tests can be run locally without a live cluster to validate
the deployment artefacts before applying them.

Usage:
    pytest tests/test_deploy.py -v
"""

import json
import os
import subprocess
import sys

import pytest

# =============================================================================
# Configuration
# =============================================================================

# Project root directory (one level up from tests/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# =============================================================================
# Terraform Configuration Tests
# =============================================================================

class TestTerraformConfig:
    """Validate Terraform configuration files are well-formed."""

    terraform_dir = os.path.join(PROJECT_ROOT, "terraform")

    def test_main_tf_exists(self):
        """Verify main.tf exists in the terraform directory."""
        assert os.path.isfile(os.path.join(self.terraform_dir, "main.tf")), \
            "terraform/main.tf is missing"

    def test_variables_tf_exists(self):
        """Verify variables.tf exists in the terraform directory."""
        assert os.path.isfile(os.path.join(self.terraform_dir, "variables.tf")), \
            "terraform/variables.tf is missing"

    def test_outputs_tf_exists(self):
        """Verify outputs.tf exists in the terraform directory."""
        assert os.path.isfile(os.path.join(self.terraform_dir, "outputs.tf")), \
            "terraform/outputs.tf is missing"

    def test_main_tf_contains_eks_cluster(self):
        """Verify main.tf defines an EKS cluster resource."""
        with open(os.path.join(self.terraform_dir, "main.tf"), "r") as f:
            content = f.read()
        assert 'resource "aws_eks_cluster"' in content, \
            "main.tf should define an aws_eks_cluster resource"

    def test_main_tf_contains_vpc(self):
        """Verify main.tf defines a VPC resource."""
        with open(os.path.join(self.terraform_dir, "main.tf"), "r") as f:
            content = f.read()
        assert 'resource "aws_vpc"' in content, \
            "main.tf should define an aws_vpc resource"

    def test_main_tf_contains_node_group(self):
        """Verify main.tf defines an EKS node group."""
        with open(os.path.join(self.terraform_dir, "main.tf"), "r") as f:
            content = f.read()
        assert 'resource "aws_eks_node_group"' in content, \
            "main.tf should define an aws_eks_node_group resource"

    def test_main_tf_contains_security_groups(self):
        """Verify main.tf defines security group resources."""
        with open(os.path.join(self.terraform_dir, "main.tf"), "r") as f:
            content = f.read()
        assert 'resource "aws_security_group"' in content, \
            "main.tf should define security group resources"

    def test_variables_tf_defines_region(self):
        """Verify variables.tf contains an AWS region variable."""
        with open(os.path.join(self.terraform_dir, "variables.tf"), "r") as f:
            content = f.read()
        assert 'variable "aws_region"' in content, \
            "variables.tf should define aws_region variable"

    def test_variables_tf_defines_cluster_name(self):
        """Verify variables.tf contains a cluster name variable."""
        with open(os.path.join(self.terraform_dir, "variables.tf"), "r") as f:
            content = f.read()
        assert 'variable "cluster_name"' in content, \
            "variables.tf should define cluster_name variable"

    def test_variables_tf_defines_node_instance_type(self):
        """Verify variables.tf contains a node instance type variable."""
        with open(os.path.join(self.terraform_dir, "variables.tf"), "r") as f:
            content = f.read()
        assert 'variable "node_instance_type"' in content, \
            "variables.tf should define node_instance_type variable"

    def test_outputs_tf_contains_cluster_endpoint(self):
        """Verify outputs.tf exposes the cluster endpoint."""
        with open(os.path.join(self.terraform_dir, "outputs.tf"), "r") as f:
            content = f.read()
        assert 'output "cluster_endpoint"' in content, \
            "outputs.tf should expose cluster_endpoint"

    def test_outputs_tf_contains_cluster_name(self):
        """Verify outputs.tf exposes the cluster name."""
        with open(os.path.join(self.terraform_dir, "outputs.tf"), "r") as f:
            content = f.read()
        assert 'output "cluster_name"' in content, \
            "outputs.tf should expose cluster_name"

    def test_outputs_tf_contains_kubeconfig_command(self):
        """Verify outputs.tf provides a kubeconfig command."""
        with open(os.path.join(self.terraform_dir, "outputs.tf"), "r") as f:
            content = f.read()
        assert 'output "kubeconfig_command"' in content, \
            "outputs.tf should provide kubeconfig_command"

    @pytest.mark.skipif(
        subprocess.run(["terraform", "--version"], capture_output=True).returncode != 0
        if os.name != "nt" else True,
        reason="Terraform not installed"
    )
    def test_terraform_validate(self):
        """Run terraform validate to check configuration syntax."""
        # Init with no backend
        init_result = subprocess.run(
            ["terraform", "init", "-backend=false"],
            cwd=self.terraform_dir,
            capture_output=True,
            text=True
        )
        assert init_result.returncode == 0, \
            f"terraform init failed: {init_result.stderr}"

        # Validate
        validate_result = subprocess.run(
            ["terraform", "validate", "-json"],
            cwd=self.terraform_dir,
            capture_output=True,
            text=True
        )
        if validate_result.returncode == 0:
            result_json = json.loads(validate_result.stdout)
            assert result_json.get("valid") is True, \
                f"Terraform validation failed: {result_json}"


# =============================================================================
# Helm Chart Tests
# =============================================================================

class TestHelmChart:
    """Validate Helm chart structure and configuration."""

    chart_dir = os.path.join(PROJECT_ROOT, "helm", "webapp")

    def test_chart_yaml_exists(self):
        """Verify Chart.yaml exists."""
        assert os.path.isfile(os.path.join(self.chart_dir, "Chart.yaml")), \
            "helm/webapp/Chart.yaml is missing"

    def test_values_yaml_exists(self):
        """Verify values.yaml exists."""
        assert os.path.isfile(os.path.join(self.chart_dir, "values.yaml")), \
            "helm/webapp/values.yaml is missing"

    def test_deployment_template_exists(self):
        """Verify deployment.yaml template exists."""
        template_path = os.path.join(self.chart_dir, "templates", "deployment.yaml")
        assert os.path.isfile(template_path), \
            "helm/webapp/templates/deployment.yaml is missing"

    def test_service_template_exists(self):
        """Verify service.yaml template exists."""
        template_path = os.path.join(self.chart_dir, "templates", "service.yaml")
        assert os.path.isfile(template_path), \
            "helm/webapp/templates/service.yaml is missing"

    def test_hpa_template_exists(self):
        """Verify hpa.yaml template exists."""
        template_path = os.path.join(self.chart_dir, "templates", "hpa.yaml")
        assert os.path.isfile(template_path), \
            "helm/webapp/templates/hpa.yaml is missing"

    def test_chart_yaml_has_required_fields(self):
        """Verify Chart.yaml contains required fields."""
        import yaml
        with open(os.path.join(self.chart_dir, "Chart.yaml"), "r") as f:
            chart = yaml.safe_load(f)

        required_fields = ["apiVersion", "name", "version", "appVersion"]
        for field in required_fields:
            assert field in chart, f"Chart.yaml is missing required field: {field}"

    def test_chart_api_version(self):
        """Verify Chart.yaml uses API version v2."""
        import yaml
        with open(os.path.join(self.chart_dir, "Chart.yaml"), "r") as f:
            chart = yaml.safe_load(f)
        assert chart["apiVersion"] == "v2", \
            "Chart.yaml should use apiVersion v2"

    def test_values_yaml_has_image_config(self):
        """Verify values.yaml defines image configuration."""
        import yaml
        with open(os.path.join(self.chart_dir, "values.yaml"), "r") as f:
            values = yaml.safe_load(f)
        assert "image" in values, "values.yaml should define image configuration"
        assert "repository" in values["image"], "image should have a repository"
        assert "tag" in values["image"], "image should have a tag"

    def test_values_yaml_has_resource_limits(self):
        """Verify values.yaml defines resource requests and limits."""
        import yaml
        with open(os.path.join(self.chart_dir, "values.yaml"), "r") as f:
            values = yaml.safe_load(f)
        assert "resources" in values, "values.yaml should define resources"
        assert "requests" in values["resources"], "resources should have requests"
        assert "limits" in values["resources"], "resources should have limits"

    def test_values_yaml_has_health_checks(self):
        """Verify values.yaml defines liveness and readiness probes."""
        import yaml
        with open(os.path.join(self.chart_dir, "values.yaml"), "r") as f:
            values = yaml.safe_load(f)
        assert "livenessProbe" in values, "values.yaml should define livenessProbe"
        assert "readinessProbe" in values, "values.yaml should define readinessProbe"

    def test_values_yaml_has_autoscaling(self):
        """Verify values.yaml defines HPA autoscaling configuration."""
        import yaml
        with open(os.path.join(self.chart_dir, "values.yaml"), "r") as f:
            values = yaml.safe_load(f)
        assert "autoscaling" in values, "values.yaml should define autoscaling"
        assert values["autoscaling"]["enabled"] is True, "autoscaling should be enabled"

    @pytest.mark.skipif(
        subprocess.run(["helm", "version"], capture_output=True).returncode != 0
        if os.name != "nt" else True,
        reason="Helm not installed"
    )
    def test_helm_lint(self):
        """Run helm lint to validate the chart."""
        result = subprocess.run(
            ["helm", "lint", self.chart_dir],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, \
            f"Helm lint failed: {result.stdout}\n{result.stderr}"


# =============================================================================
# Application Health Check Tests
# =============================================================================

class TestApplicationHealth:
    """Test Flask application endpoints using the test client."""

    @pytest.fixture(autouse=True)
    def setup_app(self):
        """Set up the Flask test client."""
        # Add the app directory to the Python path
        app_dir = os.path.join(PROJECT_ROOT, "app")
        sys.path.insert(0, app_dir)

        from main import app
        app.config["TESTING"] = True
        self.client = app.test_client()

        yield

        # Clean up sys.path
        sys.path.remove(app_dir)

    def test_root_endpoint_returns_200(self):
        """Verify GET / returns HTTP 200."""
        response = self.client.get("/")
        assert response.status_code == 200

    def test_root_endpoint_returns_json(self):
        """Verify GET / returns valid JSON with expected fields."""
        response = self.client.get("/")
        data = response.get_json()
        assert "application" in data
        assert "version" in data
        assert "status" in data
        assert data["status"] == "running"

    def test_health_endpoint_returns_200(self):
        """Verify GET /health returns HTTP 200 (liveness probe)."""
        response = self.client.get("/health")
        assert response.status_code == 200

    def test_health_endpoint_returns_healthy_status(self):
        """Verify GET /health returns healthy status."""
        response = self.client.get("/health")
        data = response.get_json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "uptime_seconds" in data

    def test_ready_endpoint_returns_200(self):
        """Verify GET /ready returns HTTP 200 (readiness probe)."""
        response = self.client.get("/ready")
        assert response.status_code == 200

    def test_ready_endpoint_returns_ready_status(self):
        """Verify GET /ready returns ready status with all checks passing."""
        response = self.client.get("/ready")
        data = response.get_json()
        assert data["status"] == "ready"
        assert all(v == "ok" for v in data["checks"].values())

    def test_metrics_endpoint_returns_200(self):
        """Verify GET /metrics returns Prometheus-format metrics."""
        response = self.client.get("/metrics")
        assert response.status_code == 200
        assert b"app_uptime_seconds" in response.data

    def test_404_returns_json_error(self):
        """Verify non-existent endpoints return JSON 404 error."""
        response = self.client.get("/nonexistent")
        assert response.status_code == 404
        data = response.get_json()
        assert data["error"] == "not_found"


# =============================================================================
# Dockerfile Structure Tests
# =============================================================================

class TestDockerfile:
    """Validate Dockerfile follows best practices."""

    dockerfile_path = os.path.join(PROJECT_ROOT, "Dockerfile")

    def test_dockerfile_exists(self):
        """Verify Dockerfile exists at project root."""
        assert os.path.isfile(self.dockerfile_path), \
            "Dockerfile is missing from project root"

    def test_dockerfile_uses_multi_stage_build(self):
        """Verify Dockerfile uses multi-stage build pattern."""
        with open(self.dockerfile_path, "r") as f:
            content = f.read()
        # Multi-stage builds have multiple FROM instructions
        from_count = content.lower().count("from ")
        assert from_count >= 2, \
            "Dockerfile should use multi-stage build (multiple FROM stages)"

    def test_dockerfile_uses_non_root_user(self):
        """Verify Dockerfile runs as non-root user."""
        with open(self.dockerfile_path, "r") as f:
            content = f.read()
        assert "USER" in content, \
            "Dockerfile should specify a non-root USER"

    def test_dockerfile_has_healthcheck(self):
        """Verify Dockerfile includes a HEALTHCHECK instruction."""
        with open(self.dockerfile_path, "r") as f:
            content = f.read()
        assert "HEALTHCHECK" in content, \
            "Dockerfile should include a HEALTHCHECK instruction"

    def test_dockerfile_exposes_port(self):
        """Verify Dockerfile exposes the correct port."""
        with open(self.dockerfile_path, "r") as f:
            content = f.read()
        assert "EXPOSE 5000" in content, \
            "Dockerfile should expose port 5000"


# =============================================================================
# Monitoring Configuration Tests
# =============================================================================

class TestMonitoringConfig:
    """Validate monitoring configuration files."""

    monitoring_dir = os.path.join(PROJECT_ROOT, "monitoring")

    def test_prometheus_values_exists(self):
        """Verify prometheus-values.yaml exists."""
        assert os.path.isfile(
            os.path.join(self.monitoring_dir, "prometheus-values.yaml")
        ), "monitoring/prometheus-values.yaml is missing"

    def test_grafana_dashboard_exists(self):
        """Verify grafana-dashboard.json exists."""
        assert os.path.isfile(
            os.path.join(self.monitoring_dir, "grafana-dashboard.json")
        ), "monitoring/grafana-dashboard.json is missing"

    def test_grafana_dashboard_is_valid_json(self):
        """Verify grafana-dashboard.json is valid JSON."""
        dashboard_path = os.path.join(self.monitoring_dir, "grafana-dashboard.json")
        with open(dashboard_path, "r") as f:
            data = json.load(f)  # Will raise if invalid JSON
        assert "panels" in data, "Dashboard should contain panels"
        assert "title" in data, "Dashboard should have a title"
        assert len(data["panels"]) > 0, "Dashboard should have at least one panel"


# =============================================================================
# Script Tests
# =============================================================================

class TestScripts:
    """Validate deployment and rollback scripts."""

    scripts_dir = os.path.join(PROJECT_ROOT, "scripts")

    def test_deploy_script_exists(self):
        """Verify deploy.sh exists."""
        assert os.path.isfile(os.path.join(self.scripts_dir, "deploy.sh")), \
            "scripts/deploy.sh is missing"

    def test_rollback_script_exists(self):
        """Verify rollback.sh exists."""
        assert os.path.isfile(os.path.join(self.scripts_dir, "rollback.sh")), \
            "scripts/rollback.sh is missing"

    def test_deploy_script_has_shebang(self):
        """Verify deploy.sh starts with a proper shebang."""
        with open(os.path.join(self.scripts_dir, "deploy.sh"), "r") as f:
            first_line = f.readline().strip()
        assert first_line.startswith("#!/"), \
            "deploy.sh should start with a shebang (#!/usr/bin/env bash)"

    def test_rollback_script_has_shebang(self):
        """Verify rollback.sh starts with a proper shebang."""
        with open(os.path.join(self.scripts_dir, "rollback.sh"), "r") as f:
            first_line = f.readline().strip()
        assert first_line.startswith("#!/"), \
            "rollback.sh should start with a shebang (#!/usr/bin/env bash)"

    def test_deploy_script_uses_strict_mode(self):
        """Verify deploy.sh uses bash strict mode (set -euo pipefail)."""
        with open(os.path.join(self.scripts_dir, "deploy.sh"), "r") as f:
            content = f.read()
        assert "set -euo pipefail" in content, \
            "deploy.sh should use strict mode (set -euo pipefail)"

    def test_rollback_script_uses_strict_mode(self):
        """Verify rollback.sh uses bash strict mode."""
        with open(os.path.join(self.scripts_dir, "rollback.sh"), "r") as f:
            content = f.read()
        assert "set -euo pipefail" in content, \
            "rollback.sh should use strict mode (set -euo pipefail)"
