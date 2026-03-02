#!/usr/bin/env bash
# =============================================================================
# Cloud DevOps Pipeline POC — Full Deployment Script
# =============================================================================
# Automated end-to-end deployment:
#   1. Validate prerequisites (aws, kubectl, helm, terraform)
#   2. Provision infrastructure with Terraform
#   3. Configure kubeconfig for EKS cluster
#   4. Deploy monitoring stack (Prometheus + Grafana)
#   5. Deploy the web application via Helm
#   6. Run post-deployment health checks
#
# Usage:
#   ./scripts/deploy.sh [--skip-infra] [--skip-monitoring] [--dry-run]
#
# Options:
#   --skip-infra       Skip Terraform provisioning (use existing cluster)
#   --skip-monitoring  Skip Prometheus/Grafana deployment
#   --dry-run          Show what would be done without executing
# =============================================================================

set -euo pipefail

# =============================================================================
# Configuration
# =============================================================================
AWS_REGION="${AWS_REGION:-eu-west-2}"
CLUSTER_NAME="${CLUSTER_NAME:-cloud-devops-pipeline-cluster}"
HELM_RELEASE="${HELM_RELEASE:-webapp}"
HELM_NAMESPACE="${HELM_NAMESPACE:-default}"
MONITORING_NAMESPACE="monitoring"

# Script directory (resolve symlinks)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Colour output for readability
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No colour

# Flags
SKIP_INFRA=false
SKIP_MONITORING=false
DRY_RUN=false

# =============================================================================
# Helper Functions
# =============================================================================

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[OK]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Parse command-line arguments
parse_args() {
    for arg in "$@"; do
        case $arg in
            --skip-infra)
                SKIP_INFRA=true
                ;;
            --skip-monitoring)
                SKIP_MONITORING=true
                ;;
            --dry-run)
                DRY_RUN=true
                ;;
            --help|-h)
                echo "Usage: $0 [--skip-infra] [--skip-monitoring] [--dry-run]"
                exit 0
                ;;
            *)
                log_error "Unknown argument: $arg"
                echo "Usage: $0 [--skip-infra] [--skip-monitoring] [--dry-run]"
                exit 1
                ;;
        esac
    done
}

# =============================================================================
# Step 1: Validate Prerequisites
# =============================================================================
validate_prerequisites() {
    log_info "Step 1/6: Validating prerequisites..."

    local missing=0

    # Check for required CLI tools
    for tool in aws kubectl helm terraform docker; do
        if command -v "$tool" &>/dev/null; then
            local version
            case $tool in
                aws)       version=$(aws --version 2>&1 | head -1) ;;
                kubectl)   version=$(kubectl version --client --short 2>/dev/null || kubectl version --client 2>&1 | head -1) ;;
                helm)      version=$(helm version --short 2>&1) ;;
                terraform) version=$(terraform version -json 2>/dev/null | grep -o '"terraform_version":"[^"]*"' || terraform version 2>&1 | head -1) ;;
                docker)    version=$(docker --version 2>&1) ;;
            esac
            log_success "$tool is installed: $version"
        else
            log_error "$tool is not installed or not in PATH"
            missing=$((missing + 1))
        fi
    done

    if [ "$missing" -gt 0 ]; then
        log_error "$missing required tool(s) missing. Please install them and retry."
        exit 1
    fi

    # Verify AWS credentials are configured
    if aws sts get-caller-identity &>/dev/null; then
        local account_id
        account_id=$(aws sts get-caller-identity --query "Account" --output text)
        log_success "AWS credentials valid (Account: $account_id)"
    else
        log_error "AWS credentials are not configured or expired."
        log_error "Run: aws configure"
        exit 1
    fi

    log_success "All prerequisites validated."
    echo ""
}

# =============================================================================
# Step 2: Provision Infrastructure with Terraform
# =============================================================================
provision_infrastructure() {
    if [ "$SKIP_INFRA" = true ]; then
        log_warn "Step 2/6: Skipping infrastructure provisioning (--skip-infra)"
        echo ""
        return
    fi

    log_info "Step 2/6: Provisioning infrastructure with Terraform..."

    cd "${PROJECT_ROOT}/terraform"

    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run: terraform init && terraform plan && terraform apply"
        cd "${PROJECT_ROOT}"
        echo ""
        return
    fi

    # Initialise Terraform
    log_info "Running terraform init..."
    terraform init -input=false

    # Plan and show changes
    log_info "Running terraform plan..."
    terraform plan -out=tfplan -input=false

    # Apply the plan
    log_info "Running terraform apply..."
    terraform apply -input=false tfplan

    # Clean up plan file
    rm -f tfplan

    log_success "Infrastructure provisioned successfully."
    cd "${PROJECT_ROOT}"
    echo ""
}

# =============================================================================
# Step 3: Configure kubeconfig
# =============================================================================
configure_kubeconfig() {
    log_info "Step 3/6: Configuring kubectl for EKS cluster..."

    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run: aws eks update-kubeconfig --region $AWS_REGION --name $CLUSTER_NAME"
        echo ""
        return
    fi

    aws eks update-kubeconfig \
        --region "$AWS_REGION" \
        --name "$CLUSTER_NAME"

    # Verify cluster connectivity
    if kubectl cluster-info &>/dev/null; then
        log_success "kubectl configured and connected to cluster."
        kubectl get nodes
    else
        log_error "Cannot connect to EKS cluster. Check your AWS credentials and cluster status."
        exit 1
    fi

    echo ""
}

# =============================================================================
# Step 4: Deploy Monitoring Stack (Prometheus + Grafana)
# =============================================================================
deploy_monitoring() {
    if [ "$SKIP_MONITORING" = true ]; then
        log_warn "Step 4/6: Skipping monitoring deployment (--skip-monitoring)"
        echo ""
        return
    fi

    log_info "Step 4/6: Deploying monitoring stack (Prometheus + Grafana)..."

    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would install kube-prometheus-stack via Helm"
        echo ""
        return
    fi

    # Add Helm repositories
    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts 2>/dev/null || true
    helm repo add grafana https://grafana.github.io/helm-charts 2>/dev/null || true
    helm repo update

    # Create monitoring namespace
    kubectl create namespace "$MONITORING_NAMESPACE" 2>/dev/null || true

    # Install Prometheus + Grafana via kube-prometheus-stack
    helm upgrade --install prometheus prometheus-community/kube-prometheus-stack \
        -f "${PROJECT_ROOT}/monitoring/prometheus-values.yaml" \
        --namespace "$MONITORING_NAMESPACE" \
        --wait \
        --timeout 300s

    log_success "Monitoring stack deployed."

    # Display monitoring access info
    log_info "Grafana access:"
    log_info "  kubectl port-forward svc/prometheus-grafana 3000:80 -n $MONITORING_NAMESPACE"
    log_info "  URL: http://localhost:3000 (admin / devops-poc-2024)"

    echo ""
}

# =============================================================================
# Step 5: Deploy the Application
# =============================================================================
deploy_application() {
    log_info "Step 5/6: Deploying the web application via Helm..."

    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run: helm upgrade --install $HELM_RELEASE helm/webapp/"
        echo ""
        return
    fi

    # Deploy using Helm with atomic flag (rolls back on failure)
    helm upgrade --install "$HELM_RELEASE" "${PROJECT_ROOT}/helm/webapp/" \
        --namespace "$HELM_NAMESPACE" \
        --wait \
        --timeout 300s \
        --atomic

    log_success "Application deployed successfully."

    # Display deployment status
    kubectl get pods -n "$HELM_NAMESPACE" -l "app.kubernetes.io/instance=${HELM_RELEASE}"
    kubectl get svc -n "$HELM_NAMESPACE" -l "app.kubernetes.io/instance=${HELM_RELEASE}"

    echo ""
}

# =============================================================================
# Step 6: Post-Deployment Health Checks
# =============================================================================
run_health_checks() {
    log_info "Step 6/6: Running post-deployment health checks..."

    if [ "$DRY_RUN" = true ]; then
        log_info "[DRY RUN] Would run health checks against deployed pods"
        echo ""
        return
    fi

    # Wait for all pods to be ready
    log_info "Waiting for pods to be ready..."
    kubectl wait --for=condition=ready pod \
        -l "app.kubernetes.io/instance=${HELM_RELEASE}" \
        -n "$HELM_NAMESPACE" \
        --timeout=120s

    # Verify rollout status
    log_info "Verifying deployment rollout..."
    kubectl rollout status deployment/"${HELM_RELEASE}-webapp" \
        -n "$HELM_NAMESPACE" \
        --timeout=120s

    # Port-forward and test endpoints
    log_info "Testing application endpoints..."
    kubectl port-forward "svc/${HELM_RELEASE}-webapp" 8080:80 -n "$HELM_NAMESPACE" &
    PF_PID=$!
    sleep 5

    local all_passed=true

    for endpoint in "/" "/health" "/ready"; do
        local http_code
        http_code=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:8080${endpoint}" 2>/dev/null || echo "000")
        if [ "$http_code" = "200" ]; then
            log_success "GET ${endpoint} -> HTTP $http_code"
        else
            log_error "GET ${endpoint} -> HTTP $http_code (expected 200)"
            all_passed=false
        fi
    done

    # Clean up port-forward
    kill "$PF_PID" 2>/dev/null || true

    if [ "$all_passed" = true ]; then
        log_success "All health checks passed."
    else
        log_error "Some health checks failed. Investigate pod logs:"
        log_error "  kubectl logs -l app.kubernetes.io/instance=${HELM_RELEASE} -n $HELM_NAMESPACE"
        exit 1
    fi

    echo ""
}

# =============================================================================
# Main Execution
# =============================================================================
main() {
    echo "============================================================"
    echo "  Cloud DevOps Pipeline POC — Deployment Script"
    echo "============================================================"
    echo ""

    parse_args "$@"

    if [ "$DRY_RUN" = true ]; then
        log_warn "Running in DRY RUN mode — no changes will be made."
        echo ""
    fi

    validate_prerequisites
    provision_infrastructure
    configure_kubeconfig
    deploy_monitoring
    deploy_application
    run_health_checks

    echo "============================================================"
    log_success "Deployment completed successfully!"
    echo "============================================================"
    echo ""
    log_info "Useful commands:"
    log_info "  kubectl get pods -n $HELM_NAMESPACE"
    log_info "  kubectl logs -l app.kubernetes.io/instance=${HELM_RELEASE} -n $HELM_NAMESPACE"
    log_info "  kubectl port-forward svc/${HELM_RELEASE}-webapp 8080:80 -n $HELM_NAMESPACE"
    log_info "  kubectl port-forward svc/prometheus-grafana 3000:80 -n $MONITORING_NAMESPACE"
    echo ""
}

main "$@"
