"""Guardrails for bronze layer workflow payloads and outputs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable


@dataclass
class BronzeGuardrailPolicy:
    """Policy controls for bronze layer workflow safety checks."""

    pipeline_name_pattern: str = r"^[a-z][a-z0-9_]{2,62}$"
    allowed_source_types: Iterable[str] = (
        "adls",
        "blob",
        "s3",
        "gcs",
        "kafka",
        "eventhub",
    )
    allowed_load_types: Iterable[str] = ("batch", "stream")
    allowed_schema_modes: Iterable[str] = ("infer", "explicit")


class BronzeLayerGuardrails:
    """Validate bronze layer generation requests and results."""

    def __init__(self, policy: BronzeGuardrailPolicy | None = None):
        self.policy = policy or BronzeGuardrailPolicy()

    def validate_payload(self, payload: Dict[str, Any]) -> None:
        required_fields = [
            "pipeline_name",
            "source_type",
            "source_path",
            "target_table",
            "load_type",
            "schema_mode",
            "checkpoint_path",
        ]
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            raise ValueError(
                f"Guardrail violation: missing required bronze fields: {', '.join(missing)}"
            )

        pipeline_name = str(payload["pipeline_name"])
        if not re.match(self.policy.pipeline_name_pattern, pipeline_name):
            raise ValueError(
                "Guardrail violation: pipeline_name must be snake_case and 3-63 characters"
            )

        source_type = str(payload["source_type"]).lower()
        if source_type not in set(self.policy.allowed_source_types):
            raise ValueError(
                f"Guardrail violation: unsupported source_type '{source_type}'"
            )

        load_type = str(payload["load_type"]).lower()
        if load_type not in set(self.policy.allowed_load_types):
            raise ValueError(
                f"Guardrail violation: unsupported load_type '{load_type}'"
            )

        schema_mode = str(payload["schema_mode"]).lower()
        if schema_mode not in set(self.policy.allowed_schema_modes):
            raise ValueError(
                f"Guardrail violation: unsupported schema_mode '{schema_mode}'"
            )

    def validate_result(self, result: Dict[str, Any]) -> None:
        status = result.get("result")
        if status not in {"success", "pending_approval"}:
            raise ValueError("Guardrail violation: invalid result status for bronze workflow")

        if not result.get("script_path"):
            raise ValueError("Guardrail violation: bronze workflow must return script_path")
