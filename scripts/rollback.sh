#!/usr/bin/env bash
# =============================================================================
# Cloud DevOps Pipeline POC — Rollback Script
# =============================================================================
# Rolls back a Helm release to the previous revision and verifies health.
#
# Usage:
#   ./scripts/rollback.sh [RELEASE_NAME] [NAMESPACE] [REVISION]
#
# Arguments:
#   RELEASE_NAME  Helm release name (default: webapp)
#   NAMESPACE     Kubernetes namespace (default: default)
#   REVISION      Specific revision to roll back to (default: previous)
#
# Examples:
#   ./scripts/rollback.sh                    # Rollback webapp to previous
#   ./scripts/rollback.sh webapp default 3   # Rollback to revision 3
# =============================================================================

set -euo pipefail

# =============================================================================
# Configuration
# =============================================================================
RELEASE_NAME="${1:-webapp}"
NAMESPACE="${2:-default}"
REVISION="${3:-}"

# Colour output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# =============================================================================
# Pre-Rollback Checks
# =============================================================================
pre_rollback_checks() {
    log_info "Pre-rollback checks..."

    # Verify Helm is installed
    if ! command -v helm &>/dev/null; then
        log_error "Helm is not installed or not in PATH."
        exit 1
    fi

    # Verify kubectl is installed and configured
    if ! command -v kubectl &>/dev/null; then
        log_error "kubectl is not installed or not in PATH."
        exit 1
    fi

    # Verify the release exists
    if ! helm status "$RELEASE_NAME" -n "$NAMESPACE" &>/dev/null; then
        log_error "Helm release '$RELEASE_NAME' not found in namespace '$NAMESPACE'."
        log_error "Available releases:"
        helm list -n "$NAMESPACE"
        exit 1
    fi

    # Show current release status
    log_info "Current release status:"
    helm history "$RELEASE_NAME" -n "$NAMESPACE" --max 5
    echo ""

    # Get current revision
    CURRENT_REVISION=$(helm history "$RELEASE_NAME" -n "$NAMESPACE" -o json | \
        python3 -c "import json,sys; data=json.load(sys.stdin); print(max(d['revision'] for d in data))" 2>/dev/null || echo "unknown")
    log_info "Current revision: $CURRENT_REVISION"

    if [ "$CURRENT_REVISION" = "1" ] && [ -z "$REVISION" ]; then
        log_error "Cannot rollback — only one revision exists."
        exit 1
    fi
}

# =============================================================================
# Execute Rollback
# =============================================================================
execute_rollback() {
    if [ -n "$REVISION" ]; then
        log_info "Rolling back '$RELEASE_NAME' to revision $REVISION..."
        helm rollback "$RELEASE_NAME" "$REVISION" \
            --namespace "$NAMESPACE" \
            --wait \
            --timeout 300s
    else
        log_info "Rolling back '$RELEASE_NAME' to previous revision..."
        helm rollback "$RELEASE_NAME" \
            --namespace "$NAMESPACE" \
            --wait \
            --timeout 300s
    fi

    log_success "Rollback command completed."
    echo ""
}

# =============================================================================
# Post-Rollback Health Verification
# =============================================================================
verify_health() {
    log_info "Verifying health after rollback..."

    # Wait for rollout to complete
    log_info "Waiting for deployment rollout..."
    kubectl rollout status "deployment/${RELEASE_NAME}-webapp" \
        -n "$NAMESPACE" \
        --timeout=120s

    # Wait for pods to be ready
    log_info "Waiting for pods to be ready..."
    kubectl wait --for=condition=ready pod \
        -l "app.kubernetes.io/instance=${RELEASE_NAME}" \
        -n "$NAMESPACE" \
        --timeout=120s

    # Display pod status
    log_info "Pod status after rollback:"
    kubectl get pods -n "$NAMESPACE" -l "app.kubernetes.io/instance=${RELEASE_NAME}" -o wide

    echo ""

    # Port-forward and test health endpoint
    log_info "Testing health endpoints..."
    kubectl port-forward "svc/${RELEASE_NAME}-webapp" 8080:80 -n "$NAMESPACE" &
    PF_PID=$!
    sleep 5

    local all_passed=true

    for endpoint in "/health" "/ready"; do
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

    echo ""

    if [ "$all_passed" = true ]; then
        log_success "Health verification passed — rollback successful."
    else
        log_error "Health checks failed after rollback."
        log_error "Manual investigation required."
        log_error "  kubectl describe pods -l app.kubernetes.io/instance=${RELEASE_NAME} -n $NAMESPACE"
        log_error "  kubectl logs -l app.kubernetes.io/instance=${RELEASE_NAME} -n $NAMESPACE --tail=50"
        exit 1
    fi

    # Show updated release history
    log_info "Release history after rollback:"
    helm history "$RELEASE_NAME" -n "$NAMESPACE" --max 5
}

# =============================================================================
# Main Execution
# =============================================================================
main() {
    echo "============================================================"
    echo "  Cloud DevOps Pipeline POC — Rollback Script"
    echo "============================================================"
    echo ""
    log_info "Release: $RELEASE_NAME"
    log_info "Namespace: $NAMESPACE"
    [ -n "$REVISION" ] && log_info "Target revision: $REVISION" || log_info "Target revision: previous"
    echo ""

    pre_rollback_checks
    execute_rollback
    verify_health

    echo ""
    echo "============================================================"
    log_success "Rollback completed and verified."
    echo "============================================================"
}

main
