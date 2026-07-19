"""Bronze layer workflow with intake template, guardrails, and approval gate."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from platform_etl.agents.human_loop import HumanLoopCoordinator, HumanLoopHooks
from platform_etl.guardrails.bronze_guardrails import BronzeLayerGuardrails
from platform_etl.workflows.profile_loader import load_workflow_profile


@dataclass
class BronzeLayerWorkflowConfig:
    """Configurable controls for bronze layer script generation."""

    output_dir: str = "src/platform_etl/engineering_etl/bronze"
    require_explicit_approval: bool = True
    file_name_template: str = "{pipeline_name}_bronze.py"
    default_trigger_mode: str = "once"


@dataclass
class BronzeLayerWorkflowHooks:
    """Optional hooks for human approval and post-generation actions."""

    fetch_from_jira: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    fetch_from_interactive: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    request_missing_fields: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    ask_for_approval: Optional[Callable[[Dict[str, Any]], bool]] = None
    post_generate: Optional[Callable[[Dict[str, Any]], None]] = None


class BronzeLayerWorkflow:
    """Generate bronze ingestion script after prompt-template intake and checks."""

    def __init__(
        self,
        repo_root: str,
        config: Optional[BronzeLayerWorkflowConfig] = None,
        hooks: Optional[BronzeLayerWorkflowHooks] = None,
        guardrails: Optional[BronzeLayerGuardrails] = None,
    ):
        self.repo_root = Path(repo_root)
        self.config = config or BronzeLayerWorkflowConfig()
        self.hooks = hooks or BronzeLayerWorkflowHooks()
        self.guardrails = guardrails or BronzeLayerGuardrails()
        self.human_loop = HumanLoopCoordinator(
            HumanLoopHooks(
                fetch_from_jira=self.hooks.fetch_from_jira,
                fetch_from_interactive=self.hooks.fetch_from_interactive,
                request_missing_fields=self.hooks.request_missing_fields,
                request_approval=self.hooks.ask_for_approval,
            )
        )

    @classmethod
    def from_profile(
        cls,
        repo_root: str,
        profile_name: Optional[str] = None,
        profile_file: Optional[str] = None,
        tenant: Optional[str] = None,
        hooks: Optional[BronzeLayerWorkflowHooks] = None,
        guardrails: Optional[BronzeLayerGuardrails] = None,
    ) -> "BronzeLayerWorkflow":
        profile = load_workflow_profile(
            repo_root=repo_root,
            profile_name=profile_name,
            profile_file=profile_file,
            tenant=tenant,
        )
        config = BronzeLayerWorkflowConfig(**profile.config)
        return cls(repo_root=repo_root, config=config, hooks=hooks, guardrails=guardrails)

    def intake_template_questions(self) -> List[Dict[str, str]]:
        """Return standard intake questions for bronze layer generation."""
        return [
            {
                "key": "pipeline_name",
                "question": "What is the bronze pipeline name in snake_case?",
            },
            {
                "key": "source_type",
                "question": "What is the source type? (adls/blob/s3/gcs/kafka/eventhub)",
            },
            {
                "key": "source_path",
                "question": "What is the source path, topic, or container URI?",
            },
            {
                "key": "target_table",
                "question": "What is the bronze target table name?",
            },
            {
                "key": "load_type",
                "question": "What load type should be used? (batch/stream)",
            },
            {
                "key": "schema_mode",
                "question": "Schema mode? (infer/explicit)",
            },
            {
                "key": "checkpoint_path",
                "question": "What checkpoint path should be used?",
            },
        ]

    def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Generate bronze script and enforce approval before write if configured."""
        required_fields = [
            "pipeline_name",
            "source_type",
            "source_path",
            "target_table",
            "load_type",
            "schema_mode",
            "checkpoint_path",
        ]
        collected_payload = self.human_loop.collect_payload(payload, required_fields)
        self.guardrails.validate_payload(collected_payload)

        pipeline_name = str(collected_payload["pipeline_name"])
        script_relative = (
            Path(self.config.output_dir)
            / self.config.file_name_template.format(pipeline_name=pipeline_name)
        )
        script_path = self.repo_root / script_relative
        generated_code = self._generate_bronze_script(collected_payload)

        approval_context = {
            "workflow": "bronze_layer_workflow",
            "script_path": str(script_relative).replace("\\", "/"),
            "intake_sources": collected_payload.get("intake_sources", []),
            "payload": collected_payload,
        }
        approved = self.human_loop.require_approval(
            collected_payload,
            approval_context,
            required=self.config.require_explicit_approval,
        )

        if self.config.require_explicit_approval and not approved:
            result = {
                "result": "pending_approval",
                "script_path": str(script_relative).replace("\\", "/"),
                "approval_required": True,
                "approval_prompt": "Approve bronze script generation? (yes/no)",
                "generated_code": generated_code,
                "intake_sources": collected_payload.get("intake_sources", []),
            }
            self.guardrails.validate_result(result)
            return result

        script_path.parent.mkdir(parents=True, exist_ok=True)
        script_path.write_text(generated_code, encoding="utf-8")

        result = {
            "result": "success",
            "script_path": str(script_relative).replace("\\", "/"),
            "approval_required": self.config.require_explicit_approval,
            "generated_code": generated_code,
            "intake_sources": collected_payload.get("intake_sources", []),
        }

        if self.hooks.post_generate is not None:
            self.hooks.post_generate(result)

        self.guardrails.validate_result(result)
        return result

    def _generate_bronze_script(self, payload: Dict[str, Any]) -> str:
        load_type = str(payload["load_type"]).lower()
        trigger_mode = payload.get("trigger_mode", self.config.default_trigger_mode)
        schema_mode = str(payload["schema_mode"]).lower()

        read_block = """
reader = spark.read
if schema_mode == "infer":
    reader = reader.option("inferSchema", "true")

df = reader.format(source_type).load(source_path)
""".strip()

        stream_block = """
reader = spark.readStream
if schema_mode == "infer":
    reader = reader.option("inferSchema", "true")

df = reader.format(source_type).load(source_path)
""".strip()

        write_batch = """
(df.write
    .format("delta")
    .mode("append")
    .saveAsTable(target_table))
""".strip()

        write_stream = """
query = (df.writeStream
    .format("delta")
    .option("checkpointLocation", checkpoint_path)
    .outputMode("append")
    .trigger(availableNow=(trigger_mode == "once"))
    .toTable(target_table))

query.awaitTermination()
""".strip()

        io_block = read_block if load_type == "batch" else stream_block
        write_block = write_batch if load_type == "batch" else write_stream

        return f'''"""Auto-generated bronze layer ingestion script."""

from pyspark.sql import SparkSession


def run_bronze_pipeline() -> None:
    spark = SparkSession.builder.appName("{payload["pipeline_name"]}").getOrCreate()

    source_type = "{payload["source_type"]}"
    source_path = "{payload["source_path"]}"
    target_table = "{payload["target_table"]}"
    schema_mode = "{schema_mode}"
    checkpoint_path = "{payload["checkpoint_path"]}"
    trigger_mode = "{trigger_mode}"

    {io_block}

    {write_block}


if __name__ == "__main__":
    run_bronze_pipeline()
'''
