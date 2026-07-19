"""Unit tests for DatabricksConnector and DatabricksApprovalGate."""

from platform_etl.agents.human_loop import DatabricksApprovalGate
from platform_etl.connectors import DatabricksAuth, DatabricksConnector


class DummyResponse:
    def __init__(self, payload, text="x"):
        self._payload = payload
        self.text = text

    def json(self):
        return self._payload

    def raise_for_status(self):
        return None


class DummySession:
    def request(self, method, url, timeout, **kwargs):
        if url.endswith("/api/2.0/clusters/get"):
            return DummyResponse({"state": "RUNNING"})
        if url.endswith("/api/2.1/jobs/runs/get"):
            return DummyResponse({"state": {"life_cycle_state": "TERMINATED"}})
        return DummyResponse({"ok": True})


def test_databricks_connector_state_helpers():
    connector = DatabricksConnector(
        DatabricksAuth("https://adb-123.azuredatabricks.net", "token")
    )
    connector._session = DummySession()

    assert connector.get_cluster_state("abc") == "RUNNING"
    assert connector.get_run_lifecycle_state(101) == "TERMINATED"


def test_databricks_approval_gate():
    class StubConnector:
        def get_run_lifecycle_state(self, run_id):
            return "TERMINATED"

    gate = DatabricksApprovalGate(connector=StubConnector())
    assert gate.can_proceed(1001) is True
