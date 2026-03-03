from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class PipelineStage:
    name: str
    required: bool


DEFAULT_STAGES: List[PipelineStage] = [
    PipelineStage("lint", True),
    PipelineStage("unit_test", True),
    PipelineStage("security_scan", True),
    PipelineStage("build", True),
    PipelineStage("deploy_staging", True),
    PipelineStage("approval_gate", True),
    PipelineStage("deploy_production", True),
]


def build_pipeline_matrix() -> Dict[str, List[str]]:
    """Return normalized pipeline stage names across supported CI providers."""
    return {
        "azure_devops": [stage.name for stage in DEFAULT_STAGES],
        "github_actions": [stage.name for stage in DEFAULT_STAGES],
        "gitlab_ci": [stage.name for stage in DEFAULT_STAGES],
    }


def validate_pipeline_matrix(matrix: Dict[str, List[str]]) -> List[str]:
    issues: List[str] = []
    required = {s.name for s in DEFAULT_STAGES if s.required}
    for provider, stages in matrix.items():
        missing = required.difference(stages)
        if missing:
            issues.append(f"{provider} missing required stages: {sorted(missing)}")
    return issues
