from __future__ import annotations

from typing import Dict, List


def validate_auth_policy(payload: Dict[str, object]) -> List[str]:
    issues: List[str] = []
    security = payload.get("security", {})
    protocols = {p.lower() for p in security.get("auth_protocols", [])}

    if "oauth" not in protocols:
        issues.append("OAuth support missing")
    if "saml" not in protocols:
        issues.append("SAML support missing")

    return issues


def validate_observability(payload: Dict[str, object]) -> List[str]:
    issues: List[str] = []
    obs = payload.get("observability", {})
    tools = {t.lower() for t in obs.get("tools", [])}

    needed = {"grafana", "prometheus"}
    missing = needed.difference(tools)
    if missing:
        issues.append(f"Missing core observability tools: {sorted(missing)}")

    if not obs.get("alerts_required", False):
        issues.append("Alerts requirement must be enabled")

    return issues


def validate_release_payload(payload: Dict[str, object]) -> List[str]:
    issues = []
    issues.extend(validate_auth_policy(payload))
    issues.extend(validate_observability(payload))
    return issues
