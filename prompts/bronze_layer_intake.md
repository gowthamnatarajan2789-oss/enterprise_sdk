# Prompt Template: Bronze Layer Intake

Use this template before running bronze layer workflow code generation.

Data source policy:
- Intake can be populated from Jira and/or interactive tool collection.
- If fields are missing, a human loop must provide completion values.
- Final human approval is required before workflow writes final artifacts.

## Standard Questions

1. What is the pipeline name in snake_case? (example: orders_ingest)
2. What is the source type? (adls/blob/s3/gcs/kafka/eventhub)
3. What is the source path, URI, or topic?
4. What is the target bronze table name?
5. What load type should be used? (batch/stream)
6. What schema mode should be used? (infer/explicit)
7. What checkpoint path should be used?
8. Do you approve code generation after preview? (yes/no)

## Response Payload Format

```yaml
pipeline_name: orders_ingest
source_type: adls
source_path: abfss://raw@storage.dfs.core.windows.net/orders/
target_table: bronze.orders
autoscale: {}
load_type: batch
schema_mode: infer
checkpoint_path: abfss://checkpoints@storage.dfs.core.windows.net/orders_ingest/
approved: false
```

Set approved to false for preview mode. Set approved to true to finalize and write script.
