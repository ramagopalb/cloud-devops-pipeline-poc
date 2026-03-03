from __future__ import annotations

import json

from src.pipeline_blueprint import build_pipeline_matrix, validate_pipeline_matrix
from src.platform_profile import demo_profile, to_release_payload
from src.policy_validator import validate_release_payload


def run_demo() -> dict:
    matrix = build_pipeline_matrix()
    matrix_issues = validate_pipeline_matrix(matrix)

    profile = demo_profile()
    payload = to_release_payload(profile)
    policy_issues = validate_release_payload(payload)

    return {
        "pipeline_matrix": matrix,
        "pipeline_issues": matrix_issues,
        "release_payload": payload,
        "policy_issues": policy_issues,
        "overall_ok": not (matrix_issues or policy_issues),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run DevOps platform POC demo")
    parser.add_argument("--demo", action="store_true", help="Run demo checks and print JSON")
    args = parser.parse_args()

    if args.demo:
        print(json.dumps(run_demo(), indent=2))
    else:
        parser.print_help()
