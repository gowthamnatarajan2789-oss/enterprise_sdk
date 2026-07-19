"""Jira REST connector utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


@dataclass
class JiraAuth:
    """Authentication and endpoint details for Jira Cloud."""

    base_url: str
    username: str
    api_token: str


class JiraConnector:
    """Thin Jira REST API client for issue lifecycle operations."""

    def __init__(self, auth: JiraAuth, timeout_seconds: int = 30):
        self.auth = auth
        self.timeout_seconds = timeout_seconds
        self._session = requests.Session()
        self._session.auth = (auth.username, auth.api_token)
        self._session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def create_issue(
        self,
        project_key: str,
        summary: str,
        issue_type: str = "Task",
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "issuetype": {"name": issue_type},
            }
        }
        if description:
            payload["fields"]["description"] = description

        return self._request("POST", "/rest/api/3/issue", json=payload)

    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        return self._request("GET", f"/rest/api/3/issue/{issue_key}")

    def get_issue_status(self, issue_key: str) -> str:
        issue = self.get_issue(issue_key)
        return issue["fields"]["status"]["name"]

    def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        payload = {"body": comment}
        return self._request("POST", f"/rest/api/3/issue/{issue_key}/comment", json=payload)

    def transition_issue(self, issue_key: str, transition_id: str) -> Dict[str, Any]:
        payload = {"transition": {"id": transition_id}}
        return self._request(
            "POST",
            f"/rest/api/3/issue/{issue_key}/transitions",
            json=payload,
        )

    def list_transitions(self, issue_key: str) -> Dict[str, Any]:
        return self._request("GET", f"/rest/api/3/issue/{issue_key}/transitions")

    def find_transition_id(self, issue_key: str, transition_name: str) -> Optional[str]:
        transitions = self.list_transitions(issue_key).get("transitions", [])
        for transition in transitions:
            if transition.get("name", "").lower() == transition_name.lower():
                return transition.get("id")
        return None

    def transition_issue_by_name(self, issue_key: str, transition_name: str) -> Dict[str, Any]:
        transition_id = self.find_transition_id(issue_key, transition_name)
        if not transition_id:
            raise ValueError(
                f"Transition '{transition_name}' was not found for issue '{issue_key}'"
            )
        return self.transition_issue(issue_key, transition_id)

    def _request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        url = f"{self.auth.base_url.rstrip('/')}{path}"
        response = self._session.request(method, url, timeout=self.timeout_seconds, **kwargs)
        response.raise_for_status()

        if not response.text:
            return {}
        return response.json()
