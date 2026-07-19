"""Human-in-the-loop gate backed by Databricks run state."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from platform_etl.connectors.databricks import DatabricksConnector


@dataclass
class DatabricksApprovalGate:
    """Gate progression based on Databricks job run lifecycle state."""

    connector: DatabricksConnector
    approved_states: Iterable[str] = ("TERMINATED", "SUCCESS")
    blocked_states: Iterable[str] = ("INTERNAL_ERROR", "SKIPPED")

    def can_proceed(self, run_id: int) -> bool:
        state = self.connector.get_run_lifecycle_state(run_id)

        blocked = {value.lower() for value in self.blocked_states}
        if state.lower() in blocked:
            return False

        approved = {value.lower() for value in self.approved_states}
        return state.lower() in approved

    def assert_can_proceed(self, run_id: int) -> None:
        state = self.connector.get_run_lifecycle_state(run_id)
        if not self.can_proceed(run_id):
            raise PermissionError(
                f"Databricks run '{run_id}' is currently in '{state}' and cannot proceed"
            )
