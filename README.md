# Proactive DevOps Platform POC

A focused POC for the Proactive Appointments DevOps Engineer role (JS11432JS), demonstrating:
- CI/CD blueprint coverage for Azure DevOps, GitHub Actions, and GitLab runners
- Terraform-driven platform baseline with OpenShift/Kubernetes deployment controls
- Observability profile checks for Grafana/Datadog/Prometheus style stacks
- Authentication policy validation for OAuth/SAML readiness

## Features
- **Pipeline matrix engine**: Emits a normalized stage plan across 3 CI systems.
- **Infrastructure profile**: Produces OpenShift-ready deployment profile (Terraform + Kubernetes).
- **Security/auth policy validator**: Verifies OAuth/SAML and mandatory controls.
- **Observability validator**: Checks for required metrics/logs/traces/alerts coverage.
- **CLI demo**: One command to generate and validate an example platform profile.

## Quick Start
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python -m src.main --demo
```

## Project Layout
```text
proactive-devops-platform-poc/
  README.md
  requirements.txt
  src/
    main.py
    pipeline_blueprint.py
    platform_profile.py
    policy_validator.py
  tests/
    test_pipeline_blueprint.py
    test_policy_validator.py
```

## Why this aligns to the JD
- Maps directly to **Azure DevOps/GitHub/GitLab CI pipelines** requirement.
- Encodes **Terraform + Kubernetes/OpenShift** platform concerns.
- Verifies **OAuth/SAML** policy presence.
- Ensures **observability readiness** before release.

## License
POC for job application/demo use.
