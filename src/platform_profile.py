from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class PlatformProfile:
    cloud: str
    iac_tool: str
    orchestrator: str
    auth_protocols: List[str]
    observability_stack: List[str]


def demo_profile() -> PlatformProfile:
    return PlatformProfile(
        cloud="azure",
        iac_tool="terraform",
        orchestrator="openshift",
        auth_protocols=["oauth", "saml"],
        observability_stack=["grafana", "prometheus", "datadog"],
    )


def to_release_payload(profile: PlatformProfile) -> Dict[str, object]:
    return {
        "platform": {
            "cloud": profile.cloud,
            "iac": profile.iac_tool,
            "orchestrator": profile.orchestrator,
        },
        "security": {
            "auth_protocols": profile.auth_protocols,
        },
        "observability": {
            "tools": profile.observability_stack,
            "alerts_required": True,
        },
    }
