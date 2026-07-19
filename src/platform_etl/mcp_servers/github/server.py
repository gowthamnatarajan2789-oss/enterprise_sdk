"""MCP server wrapper for Git operations used in GitHub delivery flows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from platform_etl.connectors.git import GitConnector


@dataclass
class GitMCPServer:
    """Expose Git operations as MCP-style tool functions."""

    connector: GitConnector

    def tool_get_current_branch(self) -> Dict[str, str]:
        return {"branch": self.connector.current_branch()}

    def tool_create_branch(self, branch_name: str, checkout: bool = True) -> Dict[str, Any]:
        self.connector.create_branch(branch_name=branch_name, checkout=checkout)
        return {"branch": branch_name, "checked_out": checkout, "result": "ok"}

    def tool_commit_paths(self, paths: List[str], message: str) -> Dict[str, str]:
        self.connector.add_paths(paths)
        sha = self.connector.commit(message)
        return {"commit_sha": sha}

    def tool_push_branch(self, remote: str = "origin", branch: str = "") -> Dict[str, Any]:
        self.connector.push(remote=remote, branch=branch)
        pushed_branch = branch or self.connector.current_branch()
        return {"remote": remote, "branch": pushed_branch, "result": "ok"}
