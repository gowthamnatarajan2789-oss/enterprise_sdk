"""CLI runner for profile-driven workflow execution."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

import yaml

from platform_etl.workflows import (
    BronzeLayerWorkflow,
    JiraClusterDeliveryWorkflow,
    load_workflow_profile,
)

SUPPORTED_WORKFLOWS = {
    "jira_cluster_delivery",
    "jira_cluster_liabrary",
    "bronze_layer_workflow",
}


def load_payload(payload_path: Path) -> Dict[str, Any]:
    suffix = payload_path.suffix.lower()
    raw = payload_path.read_text(encoding="utf-8")

    if suffix in {".yaml", ".yml"}:
        data = yaml.safe_load(raw) or {}
    elif suffix == ".json":
        data = json.loads(raw)
    else:
        raise ValueError("Unsupported payload format. Use .yaml, .yml, or .json")

    if not isinstance(data, dict):
        raise ValueError("Payload must deserialize to an object/map")
    return data


def run_workflow(
    repo_root: Path,
    profile_name: str,
    tenant: str,
    payload_path: Path,
    profile_file: Path | None = None,
    auto_approve: bool = False,
) -> Dict[str, Any]:
    profile = load_workflow_profile(
        repo_root=str(repo_root),
        profile_name=profile_name,
        profile_file=str(profile_file) if profile_file else None,
        tenant=tenant,
    )

    workflow_name = profile.workflow
    if workflow_name not in SUPPORTED_WORKFLOWS:
        raise ValueError(
            f"Unsupported workflow '{workflow_name}'. Supported: {', '.join(sorted(SUPPORTED_WORKFLOWS))}"
        )

    payload = load_payload(payload_path)

    if workflow_name in {"jira_cluster_delivery", "jira_cluster_liabrary"}:
        workflow = JiraClusterDeliveryWorkflow.from_profile(
            repo_root=str(repo_root),
            profile_name=profile_name,
            profile_file=str(profile_file) if profile_file else None,
            tenant=tenant,
        )
        return workflow.execute(payload)

    workflow = BronzeLayerWorkflow.from_profile(
        repo_root=str(repo_root),
        profile_name=profile_name,
        profile_file=str(profile_file) if profile_file else None,
        tenant=tenant,
    )

    result = workflow.execute(payload)
    if result.get("result") == "pending_approval" and auto_approve:
        approved_payload = {**payload, "approved": True}
        return workflow.execute(approved_payload)
    return result


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Enterprise SDK workflows from profile + payload")
    parser.add_argument("--profile", required=True, help="Workflow profile name")
    parser.add_argument("--tenant", default="default", help="Tenant name for profile overrides")
    parser.add_argument("--payload", required=True, help="Path to workflow payload file (.yaml/.yml/.json)")
    parser.add_argument("--repo-root", default=".", help="Repository root path")
    parser.add_argument("--profile-file", default=None, help="Optional workflow profile file path")
    parser.add_argument(
        "--auto-approve",
        action="store_true",
        help="Auto-approve pending approval workflows (useful for bronze flow)",
    )
    parser.add_argument("--output", default=None, help="Optional output result JSON file path")
    return parser


def main() -> int:
    args = build_arg_parser().parse_args()
    repo_root = Path(args.repo_root).resolve()
    payload_path = Path(args.payload).resolve()
    profile_file = Path(args.profile_file).resolve() if args.profile_file else None

    result = run_workflow(
        repo_root=repo_root,
        profile_name=args.profile,
        tenant=args.tenant,
        payload_path=payload_path,
        profile_file=profile_file,
        auto_approve=args.auto_approve,
    )

    output_json = json.dumps(result, indent=2)
    print(output_json)

    if args.output:
        Path(args.output).write_text(output_json + "\n", encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
