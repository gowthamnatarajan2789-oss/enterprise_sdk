"""Central workflow profile loader from environment or YAML files."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


@dataclass
class WorkflowProfile:
    """A named workflow profile used to configure execution behavior."""

    name: str
    workflow: str
    tenant: str
    config: Dict[str, Any]


def _default_profile_file(repo_root: str) -> Path:
    return Path(repo_root) / "configs" / "workflow_profiles.yaml"


def load_workflow_profile(
    repo_root: str,
    profile_name: Optional[str] = None,
    profile_file: Optional[str] = None,
    tenant: Optional[str] = None,
) -> WorkflowProfile:
    """Load workflow profile from YAML with environment variable fallbacks.

    Environment variables:
    - WORKFLOW_PROFILE
    - WORKFLOW_PROFILE_FILE
    - WORKFLOW_TENANT
    """

    resolved_profile_name = profile_name or os.getenv("WORKFLOW_PROFILE", "dev-default")
    resolved_tenant = tenant or os.getenv("WORKFLOW_TENANT", "default")

    resolved_profile_file = (
        Path(profile_file)
        if profile_file
        else Path(os.getenv("WORKFLOW_PROFILE_FILE", str(_default_profile_file(repo_root))))
    )

    if not resolved_profile_file.exists():
        raise FileNotFoundError(
            f"Workflow profile file not found: {resolved_profile_file}"
        )

    with resolved_profile_file.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    profiles = data.get("profiles", {})
    if resolved_profile_name not in profiles:
        available = ", ".join(sorted(profiles.keys()))
        raise ValueError(
            f"Workflow profile '{resolved_profile_name}' not found. Available profiles: {available}"
        )

    selected = profiles[resolved_profile_name] or {}
    profile_workflow = selected.get("workflow", "jira_cluster_delivery")
    profile_config = selected.get("config", {})

    tenant_overrides = (selected.get("tenants", {}) or {}).get(resolved_tenant, {})
    merged_config = {**profile_config, **tenant_overrides}

    return WorkflowProfile(
        name=resolved_profile_name,
        workflow=profile_workflow,
        tenant=resolved_tenant,
        config=merged_config,
    )
