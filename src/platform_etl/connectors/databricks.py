"""Databricks REST connector utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


@dataclass
class DatabricksAuth:
    """Authentication and endpoint details for Databricks workspace APIs."""

    workspace_url: str
    access_token: str


class DatabricksConnector:
    """Thin Databricks REST client for cluster and job lifecycle operations."""

    def __init__(self, auth: DatabricksAuth, timeout_seconds: int = 30):
        self.auth = auth
        self.timeout_seconds = timeout_seconds
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {auth.access_token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def create_cluster(self, cluster_payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/api/2.0/clusters/create", json=cluster_payload)

    def get_cluster(self, cluster_id: str) -> Dict[str, Any]:
        return self._request("GET", "/api/2.0/clusters/get", params={"cluster_id": cluster_id})

    def get_cluster_state(self, cluster_id: str) -> str:
        details = self.get_cluster(cluster_id)
        return details.get("state", "UNKNOWN")

    def run_job_now(self, job_id: int, notebook_params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"job_id": job_id}
        if notebook_params:
            payload["notebook_params"] = notebook_params
        return self._request("POST", "/api/2.1/jobs/run-now", json=payload)

    def get_run(self, run_id: int) -> Dict[str, Any]:
        return self._request("GET", "/api/2.1/jobs/runs/get", params={"run_id": run_id})

    def get_run_lifecycle_state(self, run_id: int) -> str:
        run = self.get_run(run_id)
        state = run.get("state", {})
        return state.get("life_cycle_state", "UNKNOWN")

    def _request(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        url = f"{self.auth.workspace_url.rstrip('/')}{path}"
        response = self._session.request(method, url, timeout=self.timeout_seconds, **kwargs)
        response.raise_for_status()

        if not response.text:
            return {}
        return response.json()
