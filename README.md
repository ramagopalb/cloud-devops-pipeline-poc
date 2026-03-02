# Cloud DevOps Pipeline POC — AWS + Kubernetes + Helm + Terraform

A comprehensive proof-of-concept demonstrating an **end-to-end cloud DevOps pipeline** for deploying containerised microservices to **AWS EKS** using **Terraform** for infrastructure provisioning, **Helm** for Kubernetes deployments, and **GitHub Actions** for CI/CD automation, with **Prometheus/Grafana** monitoring and observability.

This project showcases DevOps best practices for containerised cloud deployments with emphasis on **automation**, **monitoring**, and **incident response** — the core competencies required for a Senior DevOps Engineer role.

---

## Architecture

```
                            +--------------------------+
                            |     GitHub Actions       |
                            |  (CI/CD Pipeline)        |
                            |                          |
                            |  Lint -> Build -> Deploy |
                            |         -> Smoke Test    |
                            +------------+-------------+
                                         |
                          Push image      |     Helm upgrade
                     +-------------------+-------------------+
                     |                                       |
              +------v--------+                    +---------v---------+
              |  Amazon ECR   |                    |   AWS EKS Cluster |
              |  (Container   |   Pull image       |                   |
              |   Registry)   +-------------------->  +-------------+  |
              +---------------+                    |  | Webapp Pods |  |
                                                   |  | (Flask App) |  |
                                                   |  +------+------+  |
                                                   |         |         |
                                                   |  +------v------+  |
                                                   |  |   Service   |  |
                                                   |  | (ClusterIP) |  |
                                                   |  +-------------+  |
                                                   |                   |
                                                   |  +-------------+  |
                                                   |  |     HPA     |  |
                                                   |  | (Autoscaler)|  |
                                                   |  +-------------+  |
                                                   +-------------------+
                                                            |
                          +------------+--------------------+
                          |            |
                   +------v------+  +--v--------------+
                   | Prometheus  |  |    Grafana       |
                   | (Metrics &  |  | (Dashboards &   |
                   |  Alerting)  |  |  Visualisation)  |
                   +-------------+  +-----------------+

  Infrastructure Layer (Terraform):
  +---------------------------------------------------------------+
  |  VPC  |  Subnets (Public + Private)  |  Security Groups  |    |
  |  IAM Roles  |  EKS Cluster  |  Node Group (t3.medium)   |    |
  +---------------------------------------------------------------+
```

---

## Tech Stack

| Category             | Technology                                    |
|----------------------|-----------------------------------------------|
| Cloud Provider       | AWS (EKS, ECR, VPC, IAM)                      |
| Infrastructure as Code | Terraform                                   |
| Container Orchestration | Kubernetes (EKS)                            |
| Package Management   | Helm 3                                        |
| CI/CD                | GitHub Actions                                |
| Containerisation     | Docker (multi-stage builds)                   |
| Application          | Python / Flask                                |
| Monitoring           | Prometheus + Grafana                          |
| Alerting             | Prometheus Alertmanager                       |
| Scripting            | Bash                                          |
| Testing              | pytest                                        |

---

## Project Structure

```
cloud-devops-pipeline-poc/
+-- README.md                          # This file
+-- Dockerfile                         # Multi-stage Docker build
+-- requirements.txt                   # Project-level Python dependencies
+-- .gitignore                         # Git ignore rules
+-- .github/
|   +-- workflows/
|       +-- ci-cd.yaml                 # GitHub Actions CI/CD pipeline
+-- terraform/
|   +-- main.tf                        # EKS cluster, VPC, networking
|   +-- variables.tf                   # Configurable parameters
|   +-- outputs.tf                     # Cluster endpoint, kubeconfig
+-- helm/
|   +-- webapp/
|       +-- Chart.yaml                 # Helm chart metadata
|       +-- values.yaml                # Default deployment values
|       +-- templates/
|           +-- deployment.yaml        # Kubernetes Deployment
|           +-- service.yaml           # Kubernetes Service
|           +-- hpa.yaml               # HorizontalPodAutoscaler
+-- monitoring/
|   +-- prometheus-values.yaml         # Prometheus config + alerting rules
|   +-- grafana-dashboard.json         # Cluster overview dashboard
+-- scripts/
|   +-- deploy.sh                      # Full deployment automation
|   +-- rollback.sh                    # Helm rollback with verification
+-- app/
|   +-- main.py                        # Flask application
|   +-- requirements.txt               # App-specific dependencies
+-- tests/
    +-- test_deploy.py                 # Deployment validation tests
```

---

## Key Features Demonstrated

### 1. Infrastructure as Code (Terraform)
- Fully automated AWS EKS cluster provisioning
- VPC with public and private subnets across multiple AZs
- Security groups with least-privilege network policies
- Managed node groups with configurable instance types and scaling

### 2. Kubernetes Deployments (Helm)
- Templated Helm charts with configurable values
- Health checks (liveness and readiness probes)
- Resource requests and limits for pod stability
- HorizontalPodAutoscaler for automatic scaling based on CPU/memory

### 3. CI/CD Pipeline (GitHub Actions)
- Multi-stage pipeline: Lint, Build, Deploy, Smoke Test
- Terraform validation and Helm chart linting
- Docker image build with multi-stage optimisation
- Automated deployment to EKS via Helm upgrade
- Post-deployment health verification

### 4. Monitoring and Incident Response (Prometheus + Grafana)
- Prometheus metrics collection with custom alerting rules
- Alerts for: pod restart loops, high CPU utilisation, deployment failures
- Grafana dashboards for cluster-wide observability
- CPU, memory, and pod status visualisation

### 5. Deployment Automation (Bash)
- One-command deployment script with prerequisite validation
- Automated rollback with health verification
- Idempotent operations for safe re-runs

---

## Quick Start

### Prerequisites

- AWS CLI v2 configured with appropriate credentials
- Terraform >= 1.5
- kubectl >= 1.27
- Helm >= 3.12
- Docker >= 24.0
- Python >= 3.9

### Deploy Infrastructure

```bash
# 1. Provision AWS infrastructure
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan

# 2. Configure kubectl
aws eks update-kubeconfig \
  --region eu-west-2 \
  --name cloud-devops-pipeline-cluster

# 3. Deploy monitoring stack
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

helm install prometheus prometheus-community/kube-prometheus-stack \
  -f monitoring/prometheus-values.yaml \
  --namespace monitoring --create-namespace

# 4. Deploy the application
helm install webapp helm/webapp/ \
  --namespace default

# 5. Verify deployment
kubectl get pods -n default
kubectl get svc -n default
```

### One-Command Deployment

```bash
# Full automated deployment (infrastructure + monitoring + application)
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

### Rollback

```bash
# Rollback to previous release with health verification
chmod +x scripts/rollback.sh
./scripts/rollback.sh webapp default
```

---

## Testing

```bash
# Install test dependencies
pip install -r requirements.txt

# Run deployment validation tests
pytest tests/ -v
```

---

## Monitoring and Alerting

### Prometheus Alerts Configured

| Alert                  | Condition                              | Severity |
|------------------------|----------------------------------------|----------|
| PodRestartLooping      | > 3 restarts in 15 minutes             | warning  |
| HighCPUUtilisation     | > 80% CPU for 5 minutes                | critical |
| DeploymentReplicasMismatch | Desired != available for 10 minutes | warning  |

### Grafana Dashboard

Import `monitoring/grafana-dashboard.json` into Grafana for a cluster overview including:
- Node CPU and memory utilisation
- Pod status across namespaces
- Container restart counts
- Network I/O metrics

---

## Incident Response Workflow

1. **Detection**: Prometheus alerts fire based on configured thresholds
2. **Triage**: Grafana dashboards provide immediate visibility into cluster state
3. **Response**: Automated rollback script reverts to last known good release
4. **Recovery**: Health checks confirm service restoration
5. **Post-mortem**: Deployment logs and metrics retained for analysis

---

## Cleanup

```bash
# Remove application
helm uninstall webapp

# Remove monitoring
helm uninstall prometheus -n monitoring

# Destroy infrastructure
cd terraform
terraform destroy
```

---

## Author

**Ram Gopal Reddy Basireddy**
- LinkedIn: [linkedin.com/in/ram-ba-29b110261](https://www.linkedin.com/in/ram-ba-29b110261/)
- GitHub: [github.com/ramagopalb](https://github.com/ramagopalb)

---

## Licence

This project is provided as a demonstration of DevOps engineering capabilities. It is intended for educational and portfolio purposes.
