"""Tests for JiraClusterDeliveryWorkflow."""

from pathlib import Path

import pytest
import yaml

from platform_etl.workflows import (
    JiraClusterDeliveryWorkflow,
    WorkflowConfig,
    WorkflowHooks,
    WorkflowMCPClients,
)


class TestJiraClusterDeliveryWorkflow:
    def test_generates_cluster_config_and_summary(self, tmp_path: Path):
        repo_root = tmp_path
        workflow = JiraClusterDeliveryWorkflow(str(repo_root))

        result = workflow.execute(
            {
                "jira_key": "KAN-33",
                "cluster_name": "data-eng-prod-02",
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 2, "max_workers": 8},
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "production",
                },
            }
        )

        config_file = repo_root / "configs" / "clusters" / "kan-33.yaml"
        assert config_file.exists()
        content = config_file.read_text(encoding="utf-8")
        assert "cluster_name: data-eng-prod-02" in content
        assert "created_by: enterprise-sdk-automation" in content

        assert result["jira_key"] == "KAN-33"
        assert result["config_file"] == "configs/clusters/kan-33.yaml"
        assert result["branch"] == "feature/kan-33-cluster-config"
        assert result["result"] == "success"

    def test_transitions_and_pr_hooks_are_called(self, tmp_path: Path):
        transitions = []

        def create_pr(payload):
            return {
                "pr_number": 3,
                "pr_url": "https://example.com/pr/3",
                "payload": payload,
            }

        def transition_jira(jira_key, status):
            transitions.append((jira_key, status))

        def merge_pr(_):
            return {"merge_sha": "deadbeef"}

        hooks = WorkflowHooks(
            create_pr=create_pr,
            transition_jira=transition_jira,
            merge_pr=merge_pr,
        )

        workflow = JiraClusterDeliveryWorkflow(str(tmp_path), hooks=hooks)
        result = workflow.execute(
            {
                "jira_key": "KAN-34",
                "cluster_name": "data-eng-prod-03",
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 1, "max_workers": 4},
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "staging",
                },
            }
        )

        assert transitions == [("KAN-34", "In Progress"), ("KAN-34", "Done")]
        assert result["pr_number"] == 3
        assert result["merge_sha"] == "deadbeef"
        assert result["jira_status_after"] == "Done"

    def test_validation_errors_for_missing_fields(self, tmp_path: Path):
        workflow = JiraClusterDeliveryWorkflow(str(tmp_path))

        with pytest.raises(ValueError, match="Missing required fields after intake"):
            workflow.execute({"jira_key": "KAN-35"})

    def test_validation_error_for_invalid_autoscale(self, tmp_path: Path):
        workflow = JiraClusterDeliveryWorkflow(str(tmp_path))

        with pytest.raises(ValueError, match="min_workers cannot be greater"):
            workflow.execute(
                {
                    "jira_key": "KAN-35",
                    "cluster_name": "x",
                    "spark_version": "14.3.x-scala2.12",
                    "node_type_id": "Standard_D4ds_v5",
                    "driver_node_type_id": "Standard_D4ds_v5",
                    "autoscale": {"min_workers": 8, "max_workers": 2},
                    "tags": {
                        "team": "data-eng",
                        "cost_center": "CC-5678",
                        "environment": "production",
                    },
                }
            )

    def test_mcp_mode_runs_git_jira_and_databricks(self, tmp_path: Path):
        events = []

        class GitStub:
            def tool_create_branch(self, branch_name, checkout=True):
                events.append(("create_branch", branch_name, checkout))
                return {"result": "ok"}

            def tool_commit_paths(self, paths, message):
                events.append(("commit", paths, message))
                return {"commit_sha": "abc123"}

            def tool_push_branch(self, remote="origin", branch=""):
                events.append(("push", remote, branch))
                return {"result": "ok"}

        class JiraStub:
            def tool_transition_issue_by_name(self, issue_key, transition_name):
                events.append(("transition", issue_key, transition_name))
                return {"result": "ok"}

            def tool_get_issue_status(self, issue_key):
                events.append(("status", issue_key))
                return {"issue_key": issue_key, "status": "Done"}

        class DatabricksStub:
            def tool_create_cluster(self, cluster_payload):
                events.append(("create_cluster", cluster_payload["cluster_name"]))
                return {"cluster_id": "c-123"}

            def tool_get_cluster_state(self, cluster_id):
                events.append(("cluster_state", cluster_id))
                return {"cluster_id": cluster_id, "state": "RUNNING"}

        workflow = JiraClusterDeliveryWorkflow(
            str(tmp_path),
            mcp_clients=WorkflowMCPClients(
                jira=JiraStub(),
                git=GitStub(),
                databricks=DatabricksStub(),
            ),
            config=WorkflowConfig(enable_databricks=True),
        )

        result = workflow.execute(
            {
                "jira_key": "KAN-36",
                "cluster_name": "data-eng-prod-04",
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 2, "max_workers": 6},
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "production",
                },
            }
        )

        assert ("transition", "KAN-36", "In Progress") in events
        assert ("transition", "KAN-36", "Done") in events
        assert ("create_cluster", "data-eng-prod-04") in events
        assert result["git_commit_sha"] == "abc123"
        assert result["databricks_cluster_id"] == "c-123"
        assert result["jira_status_after"] == "Done"

    def test_mcp_mode_can_disable_git_actions(self, tmp_path: Path):
        class GitStub:
            def tool_create_branch(self, branch_name, checkout=True):
                raise AssertionError("git should be disabled")

        class JiraStub:
            def tool_transition_issue_by_name(self, issue_key, transition_name):
                return {"result": "ok"}

            def tool_get_issue_status(self, issue_key):
                return {"issue_key": issue_key, "status": "Done"}

        workflow = JiraClusterDeliveryWorkflow(
            str(tmp_path),
            mcp_clients=WorkflowMCPClients(jira=JiraStub(), git=GitStub()),
            config=WorkflowConfig(enable_git=False),
        )

        result = workflow.execute(
            {
                "jira_key": "KAN-37",
                "cluster_name": "data-eng-prod-05",
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 1, "max_workers": 3},
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "staging",
                },
            }
        )

        assert result["git_commit_sha"] is None

    def test_guardrails_block_invalid_jira_key(self, tmp_path: Path):
        workflow = JiraClusterDeliveryWorkflow(str(tmp_path))

        with pytest.raises(ValueError, match="Guardrail violation"):
            workflow.execute(
                {
                    "jira_key": "invalid-key",
                    "cluster_name": "data-eng-prod-06",
                    "spark_version": "14.3.x-scala2.12",
                    "node_type_id": "Standard_D4ds_v5",
                    "driver_node_type_id": "Standard_D4ds_v5",
                    "autoscale": {"min_workers": 1, "max_workers": 2},
                    "tags": {
                        "team": "data-eng",
                        "cost_center": "CC-5678",
                        "environment": "production",
                    },
                }
            )

    def test_from_profile_loads_yaml_and_applies_config(self, tmp_path: Path):
        profile_file = tmp_path / "workflow_profiles.yaml"
        profile_file.write_text(
            yaml.safe_dump(
                {
                    "profiles": {
                        "dev-default": {
                            "workflow": "jira_cluster_delivery",
                            "config": {
                                "enable_git": False,
                                "enable_jira": False,
                                "use_mcp": True,
                            },
                            "tenants": {
                                "tenant-a": {
                                    "enable_databricks": True,
                                }
                            },
                        }
                    }
                }
            ),
            encoding="utf-8",
        )

        workflow = JiraClusterDeliveryWorkflow.from_profile(
            repo_root=str(tmp_path),
            profile_name="dev-default",
            profile_file=str(profile_file),
            tenant="tenant-a",
        )

        assert workflow.config.enable_git is False
        assert workflow.config.enable_jira is False
        assert workflow.config.enable_databricks is True

    def test_intake_from_jira_interactive_and_human_loop(self, tmp_path: Path):
        def fetch_from_jira(_):
            return {
                "jira_key": "KAN-38",
                "cluster_name": "data-eng-prod-08",
            }

        def fetch_from_interactive(_):
            return {
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 2, "max_workers": 8},
            }

        def request_missing_fields(ctx):
            assert "tags" in ctx["missing_fields"]
            return {
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "production",
                }
            }

        hooks = WorkflowHooks(
            fetch_from_jira=fetch_from_jira,
            fetch_from_interactive=fetch_from_interactive,
            request_missing_fields=request_missing_fields,
        )

        workflow = JiraClusterDeliveryWorkflow(str(tmp_path), hooks=hooks)
        result = workflow.execute({})

        assert result["result"] == "success"
        assert result["jira_key"] == "KAN-38"

    def test_requires_human_approval_before_pr_when_enabled(self, tmp_path: Path):
        workflow = JiraClusterDeliveryWorkflow(
            str(tmp_path),
            config=WorkflowConfig(require_human_approval_before_pr=True),
        )

        result = workflow.execute(
            {
                "jira_key": "KAN-39",
                "cluster_name": "data-eng-prod-09",
                "spark_version": "14.3.x-scala2.12",
                "node_type_id": "Standard_D4ds_v5",
                "driver_node_type_id": "Standard_D4ds_v5",
                "autoscale": {"min_workers": 2, "max_workers": 8},
                "tags": {
                    "team": "data-eng",
                    "cost_center": "CC-5678",
                    "environment": "production",
                },
            }
        )

        assert result["result"] == "pending_approval"
        assert result["approval_required"] is True
