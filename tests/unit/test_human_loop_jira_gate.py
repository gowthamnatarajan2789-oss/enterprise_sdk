"""Unit tests for JiraApprovalGate."""

import pytest

from platform_etl.agents.human_loop import JiraApprovalGate


class StubConnector:
    def __init__(self, status):
        self.status = status

    def get_issue_status(self, issue_key):
        return self.status


def test_can_proceed_true_for_approved_status():
    gate = JiraApprovalGate(connector=StubConnector("In Progress"))
    assert gate.can_proceed("KAN-33") is True


def test_can_proceed_false_for_blocked_status():
    gate = JiraApprovalGate(connector=StubConnector("Blocked"))
    assert gate.can_proceed("KAN-33") is False


def test_assert_can_proceed_raises_for_non_approved():
    gate = JiraApprovalGate(connector=StubConnector("To Do"))
    with pytest.raises(PermissionError):
        gate.assert_can_proceed("KAN-33")
