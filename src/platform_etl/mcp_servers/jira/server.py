"""MCP server wrapper for Jira tool operations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from platform_etl.connectors.jira import JiraConnector


@dataclass
class JiraMCPServer:
    """Expose Jira operations as MCP-style tool functions."""

    connector: JiraConnector

    def tool_create_issue(
        self,
        project_key: str,
        summary: str,
        issue_type: str = "Task",
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.connector.create_issue(
            project_key=project_key,
            summary=summary,
            issue_type=issue_type,
            description=description,
        )

    def tool_get_issue_status(self, issue_key: str) -> Dict[str, str]:
        status = self.connector.get_issue_status(issue_key)
        return {"issue_key": issue_key, "status": status}

    def tool_transition_issue_by_name(self, issue_key: str, transition_name: str) -> Dict[str, Any]:
        self.connector.transition_issue_by_name(issue_key, transition_name)
        return {
            "issue_key": issue_key,
            "transition_name": transition_name,
            "result": "ok",
        }

    def tool_add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        result = self.connector.add_comment(issue_key, comment)
        return {"issue_key": issue_key, "comment_result": result}
