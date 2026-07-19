"""Human-in-the-loop gate backed by Git branch policy checks."""

from __future__ import annotations

from dataclasses import dataclass

from platform_etl.connectors.git import GitConnector


@dataclass
class GitApprovalGate:
    """Gate progression based on branch naming and detached-head checks."""

    connector: GitConnector

    def can_proceed(self, required_prefix: str = "feature/") -> bool:
        branch = self.connector.current_branch()
        if not branch:
            return False
        if branch == "HEAD":
            return False
        return branch.startswith(required_prefix)

    def assert_can_proceed(self, required_prefix: str = "feature/") -> None:
        branch = self.connector.current_branch()
        if not self.can_proceed(required_prefix=required_prefix):
            raise PermissionError(
                f"Current branch '{branch}' does not match required prefix '{required_prefix}'"
            )
