"""MCP server wrapper for Databricks tool operations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from platform_etl.connectors.databricks import DatabricksConnector


@dataclass
class DatabricksMCPServer:
    """Expose Databricks operations as MCP-style tool functions."""

    connector: DatabricksConnector

    def tool_create_cluster(self, cluster_payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.connector.create_cluster(cluster_payload)

    def tool_get_cluster_state(self, cluster_id: str) -> Dict[str, str]:
        state = self.connector.get_cluster_state(cluster_id)
        return {"cluster_id": cluster_id, "state": state}

    def tool_run_job_now(self, job_id: int, notebook_params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        return self.connector.run_job_now(job_id=job_id, notebook_params=notebook_params)

    def tool_get_run_lifecycle_state(self, run_id: int) -> Dict[str, str]:
        state = self.connector.get_run_lifecycle_state(run_id)
        return {"run_id": str(run_id), "life_cycle_state": state}
