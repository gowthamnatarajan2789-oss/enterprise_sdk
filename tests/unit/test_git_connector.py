"""Unit tests for GitConnector and GitApprovalGate."""

import pytest

from platform_etl.agents.human_loop import GitApprovalGate
from platform_etl.connectors import GitConnector


class StubGitConnector:
    def __init__(self, branch):
        self._branch = branch

    def current_branch(self):
        return self._branch


def test_git_approval_gate_accepts_feature_branch():
    gate = GitApprovalGate(connector=StubGitConnector("feature/kan-35-cluster-config"))
    assert gate.can_proceed() is True


def test_git_approval_gate_rejects_invalid_branch():
    gate = GitApprovalGate(connector=StubGitConnector("master"))
    assert gate.can_proceed() is False
    with pytest.raises(PermissionError):
        gate.assert_can_proceed()


def test_git_connector_last_commit_sha(monkeypatch):
    connector = GitConnector(repo_path=".")

    class Result:
        def __init__(self, stdout):
            self.stdout = stdout

    def fake_run(cmd, check, capture_output, text):
        assert cmd[0] == "git"
        return Result("abc123\n")

    monkeypatch.setattr("subprocess.run", fake_run)
    assert connector.last_commit_sha() == "abc123"
