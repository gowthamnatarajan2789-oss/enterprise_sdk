"""Guardrails for workflow payload and result validation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable


@dataclass
class WorkflowGuardrailPolicy:
    """Policy controls for validating workflow payloads and outputs."""

    jira_key_pattern: str = r"^[A-Z][A-Z0-9]+-\d+$"
    required_tags: Iterable[str] = ("team", "cost_center", "environment")
    allowed_environments: Iterable[str] = ("development", "staging", "production", "test")
    min_workers_floor: int = 1
    max_workers_ceiling: int = 100
    required_result: str = "success"


class WorkflowGuardrails:
    """Apply policy-based checks to protect workflow execution quality."""

    def __init__(self, policy: WorkflowGuardrailPolicy | None = None):
        self.policy = policy or WorkflowGuardrailPolicy()

    def validate_payload(self, payload: Dict[str, Any]) -> None:
        jira_key = payload.get("jira_key", "")
        if not re.match(self.policy.jira_key_pattern, jira_key):
            raise ValueError(
                "Guardrail violation: jira_key must match pattern <PROJECT>-<NUMBER> (e.g., KAN-32)"
            )

        tags = payload.get("tags", {})
        missing_tags = [key for key in self.policy.required_tags if key not in tags]
        if missing_tags:
            raise ValueError(f"Guardrail violation: missing required tags: {', '.join(missing_tags)}")

        environment = str(tags.get("environment", "")).lower()
        allowed = {env.lower() for env in self.policy.allowed_environments}
        if environment not in allowed:
            raise ValueError(
                f"Guardrail violation: environment '{tags.get('environment')}' is not allowed"
            )

        autoscale = payload.get("autoscale", {})
        min_workers = autoscale.get("min_workers")
        max_workers = autoscale.get("max_workers")
        if isinstance(min_workers, int) and min_workers < self.policy.min_workers_floor:
            raise ValueError(
                f"Guardrail violation: min_workers must be >= {self.policy.min_workers_floor}"
            )
        if isinstance(max_workers, int) and max_workers > self.policy.max_workers_ceiling:
            raise ValueError(
                f"Guardrail violation: max_workers must be <= {self.policy.max_workers_ceiling}"
            )

    def validate_branch(self, branch: str, required_prefix: str = "feature/") -> None:
        if not branch.startswith(required_prefix):
            raise ValueError(
                f"Guardrail violation: branch '{branch}' must start with '{required_prefix}'"
            )

    def validate_result(self, result: Dict[str, Any]) -> None:
        if result.get("result") != self.policy.required_result:
            raise ValueError("Guardrail violation: workflow result is not marked as success")

        required_keys = ["jira_key", "config_file", "branch", "result"]
        missing = [key for key in required_keys if key not in result or result[key] is None]
        if missing:
            raise ValueError(
                f"Guardrail violation: workflow result missing required keys: {', '.join(missing)}"
            )
