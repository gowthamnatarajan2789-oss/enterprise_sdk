"""Human-in-the-loop gate backed by Jira issue status."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from platform_etl.connectors.jira import JiraConnector


@dataclass
class JiraApprovalGate:
    """Gate workflow progression based on Jira status decisions."""

    connector: JiraConnector
    approved_statuses: Iterable[str] = ("In Progress", "Done")
    blocked_statuses: Iterable[str] = ("Blocked", "Rejected")

    def can_proceed(self, issue_key: str) -> bool:
        """Return True only if issue status is explicitly approved."""
        status = self.connector.get_issue_status(issue_key)

        blocked = {value.lower() for value in self.blocked_statuses}
        if status.lower() in blocked:
            return False

        approved = {value.lower() for value in self.approved_statuses}
        return status.lower() in approved

    def assert_can_proceed(self, issue_key: str) -> None:
        """Raise an error if workflow should not continue."""
        status = self.connector.get_issue_status(issue_key)
        if not self.can_proceed(issue_key):
            raise PermissionError(
                f"Issue '{issue_key}' is currently in '{status}' and cannot proceed"
            )
