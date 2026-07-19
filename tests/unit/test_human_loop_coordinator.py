"""Unit tests for shared HumanLoopCoordinator."""

import pytest

from platform_etl.agents.human_loop import HumanLoopCoordinator, HumanLoopHooks


def test_collect_payload_merges_sources_and_human_completion():
    hooks = HumanLoopHooks(
        fetch_from_jira=lambda _: {"a": 1},
        fetch_from_interactive=lambda _: {"b": 2},
        request_missing_fields=lambda ctx: {"c": 3} if "c" in ctx["missing_fields"] else {},
    )
    coordinator = HumanLoopCoordinator(hooks)

    result = coordinator.collect_payload({}, required_fields=["a", "b", "c"])

    assert result["a"] == 1
    assert result["b"] == 2
    assert result["c"] == 3
    assert result["intake_sources"] == ["jira", "interactive", "human_loop"]


def test_collect_payload_raises_when_still_missing():
    coordinator = HumanLoopCoordinator(HumanLoopHooks())

    with pytest.raises(ValueError, match="Missing required fields after intake and human loop"):
        coordinator.collect_payload({}, required_fields=["x"])


def test_require_approval_behavior():
    coordinator = HumanLoopCoordinator(HumanLoopHooks(request_approval=lambda _: True))

    assert coordinator.require_approval({"approved": False}, {"ctx": 1}, required=True) is True
    assert coordinator.require_approval({"approved": True}, {"ctx": 1}, required=True) is True
    assert coordinator.require_approval({}, {"ctx": 1}, required=False) is True


def test_require_approval_false_without_hook_or_flag():
    coordinator = HumanLoopCoordinator(HumanLoopHooks())
    assert coordinator.require_approval({"approved": False}, {"ctx": 1}, required=True) is False
