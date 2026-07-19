"""Reusable human-loop coordinator for intake and approval contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Optional


@dataclass
class HumanLoopHooks:
    """Generic hook contract for multi-source intake and approval."""

    fetch_from_jira: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    fetch_from_interactive: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    request_missing_fields: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    request_approval: Optional[Callable[[Dict[str, Any]], bool]] = None


class HumanLoopCoordinator:
    """Shared helper for collecting payload data and gating approvals."""

    def __init__(self, hooks: Optional[HumanLoopHooks] = None):
        self.hooks = hooks or HumanLoopHooks()

    def collect_payload(
        self,
        payload: Dict[str, Any],
        required_fields: Iterable[str],
    ) -> Dict[str, Any]:
        """Collect payload from Jira/interactive sources and human completion loop."""
        collected: Dict[str, Any] = {}
        intake_sources = []

        if self.hooks.fetch_from_jira is not None:
            jira_data = self.hooks.fetch_from_jira(payload) or {}
            if jira_data:
                collected.update(jira_data)
                intake_sources.append("jira")

        if self.hooks.fetch_from_interactive is not None:
            interactive_data = self.hooks.fetch_from_interactive(payload) or {}
            if interactive_data:
                collected.update(interactive_data)
                intake_sources.append("interactive")

        collected.update(payload)

        missing = self.missing_required_fields(collected, required_fields)
        if missing and self.hooks.request_missing_fields is not None:
            completion = self.hooks.request_missing_fields(
                {
                    "missing_fields": missing,
                    "current_payload": collected,
                    "required_fields": list(required_fields),
                }
            ) or {}
            collected.update(completion)
            intake_sources.append("human_loop")

        remaining = self.missing_required_fields(collected, required_fields)
        if remaining:
            raise ValueError(
                "Missing required fields after intake and human loop: "
                + ", ".join(remaining)
            )

        collected["intake_sources"] = intake_sources or ["direct_payload"]
        return collected

    def require_approval(
        self,
        payload: Dict[str, Any],
        approval_context: Dict[str, Any],
        required: bool,
    ) -> bool:
        """Return True when approval is satisfied or not required."""
        if not required:
            return True

        if bool(payload.get("approved", False)):
            return True

        if self.hooks.request_approval is not None:
            return bool(self.hooks.request_approval(approval_context))

        return False

    @staticmethod
    def missing_required_fields(payload: Dict[str, Any], required_fields: Iterable[str]) -> list[str]:
        """Compute which required fields are absent or blank."""
        missing: list[str] = []
        for field in required_fields:
            if field not in payload or payload.get(field) in (None, ""):
                missing.append(field)
        return missing
