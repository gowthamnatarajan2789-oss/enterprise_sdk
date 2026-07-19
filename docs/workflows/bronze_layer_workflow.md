# Flow: bronze_layer_workflow

## Purpose

Generate bronze ingestion script code from a standard intake template, enforce guardrails, and require approval before writing script.

Intake policy:
- Intake can come from Jira and/or interactive collection tools.
- If collected data is incomplete, human loop is used to fill missing fields.
- Even with complete data, explicit human approval is required before final script write.

## Flow Diagram

```mermaid
flowchart TD
    A[Collect Intake Template Answers] --> B[Validate Required Fields]
    B --> C[Apply Bronze Guardrails]
    C --> D[Generate Script Preview]
    D --> E{Approved?}
    E -->|No| F[Return pending_approval + code preview]
    E -->|Yes| G[Write Script to Output Path]
    G --> H[Return success + script_path]
```

## Steps To Run

1. Use prompt template at prompts/bronze_layer_intake.md.
2. Fill all standard questions and build payload.
3. Set approved to false for preview.
4. Execute BronzeLayerWorkflow and review generated_code.
5. Set approved to true and run again to write script.
6. Validate generated script in src/platform_etl/engineering_etl/bronze.

## Python Example

```python
from platform_etl.workflows import BronzeLayerWorkflow

workflow = BronzeLayerWorkflow.from_profile(
    repo_root=".",
    profile_name="bronze-dev-default",
    tenant="tenant-a",
)

preview = workflow.execute(
    {
        "pipeline_name": "orders_ingest",
        "source_type": "adls",
        "source_path": "abfss://raw@storage.dfs.core.windows.net/orders/",
        "target_table": "bronze.orders",
        "load_type": "batch",
        "schema_mode": "infer",
        "checkpoint_path": "abfss://checkpoints@storage.dfs.core.windows.net/orders_ingest/",
        "approved": False,
    }
)

final = workflow.execute({**preview, "approved": True})
```
