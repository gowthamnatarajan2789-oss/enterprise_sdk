"""Tests for bronze layer workflow generation and approval behavior."""

from pathlib import Path

import pytest
import yaml

from platform_etl.workflows import BronzeLayerWorkflow, BronzeLayerWorkflowHooks


class TestBronzeLayerWorkflow:
    def test_intake_template_has_standard_questions(self, tmp_path: Path):
        workflow = BronzeLayerWorkflow(str(tmp_path))
        questions = workflow.intake_template_questions()

        keys = [item["key"] for item in questions]
        assert "pipeline_name" in keys
        assert "source_type" in keys
        assert "approved" not in keys

    def test_returns_pending_approval_when_not_approved(self, tmp_path: Path):
        workflow = BronzeLayerWorkflow(str(tmp_path))

        result = workflow.execute(
            {
                "pipeline_name": "orders_ingest",
                "source_type": "adls",
                "source_path": "abfss://raw@account/orders/",
                "target_table": "bronze.orders",
                "load_type": "batch",
                "schema_mode": "infer",
                "checkpoint_path": "abfss://checkpoints@account/orders_ingest/",
                "approved": False,
            }
        )

        assert result["result"] == "pending_approval"
        assert "generated_code" in result

    def test_writes_script_when_approved(self, tmp_path: Path):
        workflow = BronzeLayerWorkflow(str(tmp_path))

        result = workflow.execute(
            {
                "pipeline_name": "orders_ingest",
                "source_type": "adls",
                "source_path": "abfss://raw@account/orders/",
                "target_table": "bronze.orders",
                "load_type": "batch",
                "schema_mode": "infer",
                "checkpoint_path": "abfss://checkpoints@account/orders_ingest/",
                "approved": True,
            }
        )

        script_file = tmp_path / "src" / "platform_etl" / "engineering_etl" / "bronze" / "orders_ingest_bronze.py"
        assert script_file.exists()
        assert result["result"] == "success"

    def test_guardrails_reject_invalid_source_type(self, tmp_path: Path):
        workflow = BronzeLayerWorkflow(str(tmp_path))

        with pytest.raises(ValueError, match="Guardrail violation"):
            workflow.execute(
                {
                    "pipeline_name": "orders_ingest",
                    "source_type": "ftp",
                    "source_path": "x",
                    "target_table": "bronze.orders",
                    "load_type": "batch",
                    "schema_mode": "infer",
                    "checkpoint_path": "x",
                    "approved": False,
                }
            )

    def test_can_load_from_profile(self, tmp_path: Path):
        profile_file = tmp_path / "workflow_profiles.yaml"
        profile_file.write_text(
            yaml.safe_dump(
                {
                    "profiles": {
                        "bronze-dev-default": {
                            "workflow": "bronze_layer_workflow",
                            "config": {
                                "output_dir": "generated/bronze",
                                "require_explicit_approval": True,
                                "file_name_template": "{pipeline_name}.py",
                                "default_trigger_mode": "once",
                            },
                            "tenants": {
                                "tenant-a": {
                                    "output_dir": "generated/bronze/tenant_a",
                                }
                            },
                        }
                    }
                }
            ),
            encoding="utf-8",
        )

        workflow = BronzeLayerWorkflow.from_profile(
            repo_root=str(tmp_path),
            profile_name="bronze-dev-default",
            profile_file=str(profile_file),
            tenant="tenant-a",
        )

        assert workflow.config.output_dir == "generated/bronze/tenant_a"

    def test_intake_can_merge_jira_interactive_and_human_loop(self, tmp_path: Path):
        def fetch_from_jira(_):
            return {
                "pipeline_name": "orders_ingest",
                "source_type": "adls",
            }

        def fetch_from_interactive(_):
            return {
                "source_path": "abfss://raw@account/orders/",
                "target_table": "bronze.orders",
                "load_type": "batch",
            }

        def request_missing_fields(ctx):
            assert "schema_mode" in ctx["missing_fields"]
            return {
                "schema_mode": "infer",
                "checkpoint_path": "abfss://checkpoints@account/orders/",
            }

        workflow = BronzeLayerWorkflow(
            str(tmp_path),
            hooks=BronzeLayerWorkflowHooks(
                fetch_from_jira=fetch_from_jira,
                fetch_from_interactive=fetch_from_interactive,
                request_missing_fields=request_missing_fields,
                ask_for_approval=lambda _: False,
            ),
        )

        result = workflow.execute({"approved": False})
        assert result["result"] == "pending_approval"
        assert "human_loop" in result["intake_sources"]
