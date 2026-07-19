"""Git command connector utilities."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class GitConnector:
    """Thin wrapper around non-interactive git commands for automation."""

    repo_path: str

    def _run(self, args: List[str]) -> str:
        result = subprocess.run(
            ["git", "-C", self.repo_path, *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def current_branch(self) -> str:
        return self._run(["branch", "--show-current"])

    def create_branch(self, branch_name: str, checkout: bool = True) -> None:
        self._run(["branch", branch_name])
        if checkout:
            self.checkout(branch_name)

    def checkout(self, branch_name: str) -> None:
        self._run(["checkout", branch_name])

    def add_paths(self, paths: List[str]) -> None:
        normalized = [str(Path(path).as_posix()) for path in paths]
        self._run(["add", *normalized])

    def commit(self, message: str) -> str:
        self._run(["commit", "-m", message])
        return self._run(["rev-parse", "HEAD"])

    def push(self, remote: str = "origin", branch: str = "") -> None:
        target = branch or self.current_branch()
        self._run(["push", remote, target])

    def last_commit_sha(self) -> str:
        return self._run(["rev-parse", "HEAD"])
