"""Tests for workflow runner command helpers."""

from pathlib import Path
import importlib.util

import yaml


def _load_run_workflow() -> callable:
    repo_root = Path(__file__).resolve().parents[2]
    module_path = repo_root / "scripts" / "run_workflow.py"
    spec = importlib.util.spec_from_file_location("run_workflow_script", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load run_workflow.py module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.run_workflow


run_workflow = _load_run_workflow()


class TestWorkflowRunner:
    def test_runs_bronze_profile_and_returns_pending(self, tmp_path: Path):
        (tmp_path / "configs").mkdir(parents=True)

        profile = {
            "profiles": {
                "bronze-dev-default": {
                    "workflow": "bronze_layer_workflow",
                    "config": {
                        "output_dir": "generated/bronze",
                        "require_explicit_approval": True,
                        "file_name_template": "{pipeline_name}.py",
                        "default_trigger_mode": "once",
                    }
                }
            }
        }
        (tmp_path / "configs" / "workflow_profiles.yaml").write_text(
            yaml.safe_dump(profile),
            encoding="utf-8",
        )

        payload = {
            "pipeline_name": "orders_ingest",
            "source_type": "adls",
            "source_path": "abfss://raw@account/orders/",
            "target_table": "bronze.orders",
            "load_type": "batch",
            "schema_mode": "infer",
            "checkpoint_path": "abfss://checkpoints@account/orders/",
            "approved": False,
        }
        payload_file = tmp_path / "payload.yaml"
        payload_file.write_text(yaml.safe_dump(payload), encoding="utf-8")

        result = run_workflow(
            repo_root=tmp_path,
            profile_name="bronze-dev-default",
            tenant="default",
            payload_path=payload_file,
        )

        assert result["result"] == "pending_approval"

    def test_runs_bronze_profile_with_auto_approve(self, tmp_path: Path):
        (tmp_path / "configs").mkdir(parents=True)

        profile = {
            "profiles": {
                "bronze-dev-default": {
                    "workflow": "bronze_layer_workflow",
                    "config": {
                        "output_dir": "generated/bronze",
                        "require_explicit_approval": True,
                        "file_name_template": "{pipeline_name}.py",
                        "default_trigger_mode": "once",
                    }
                }
            }
        }
        (tmp_path / "configs" / "workflow_profiles.yaml").write_text(
            yaml.safe_dump(profile),
            encoding="utf-8",
        )

        payload = {
            "pipeline_name": "orders_ingest",
            "source_type": "adls",
            "source_path": "abfss://raw@account/orders/",
            "target_table": "bronze.orders",
            "load_type": "batch",
            "schema_mode": "infer",
            "checkpoint_path": "abfss://checkpoints@account/orders/",
            "approved": False,
        }
        payload_file = tmp_path / "payload.yaml"
        payload_file.write_text(yaml.safe_dump(payload), encoding="utf-8")

        result = run_workflow(
            repo_root=tmp_path,
            profile_name="bronze-dev-default",
            tenant="default",
            payload_path=payload_file,
            auto_approve=True,
        )

        assert result["result"] == "success"
        assert (tmp_path / "generated" / "bronze" / "orders_ingest.py").exists()
