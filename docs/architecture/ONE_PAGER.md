# Enterprise SDK One Pager

## What This Product Solves

Enterprise SDK is a profile-driven workflow platform that orchestrates Jira, Databricks, and Git operations through MCP-compatible tool wrappers and reusable human-in-the-loop controls.

## Core Value

- One command to run workflow by profile, tenant, and payload.
- Reusable workflow engine with configurable tool orchestration.
- Guardrail-first execution to improve reliability and auditability.
- Mandatory approval gates before protected actions like PR or code write.

## Reference Flows

1. jira_cluster_delivery
- Builds cluster YAML
- Performs optional Databricks checks
- Executes Git steps and PR lifecycle
- Transitions Jira states

2. bronze_layer_workflow
- Collects standardized intake
- Generates bronze ingestion script
- Uses pending approval mode before final write

## Execution Model

```mermaid
flowchart LR
  A[Profile + Tenant + Payload] --> B[Workflow Runner]
  B --> C[Master Workflow]
  C --> D[HumanLoopCoordinator]
  C --> E[MCP Tool Servers]
  D --> F[Approval Gate]
  E --> G[Jira / Databricks / Git Actions]
  F --> H[Final Artifact + Audit Output]
  G --> H
```

## Shared Components

- HumanLoopCoordinator: intake merge + missing-field completion + approval gating.
- Guardrails: payload and result policy enforcement.
- Workflow Profiles: environment/tenant behavior without code changes.

## Operational Entry Point

Run any supported flow:

```bash
python scripts/run_workflow.py --profile <profile> --tenant <tenant> --payload <payload.yaml>
```

Optional:
- `--auto-approve` for controlled automation scenarios.
- `--profile-file` to use custom profile configs.
- `--output` to persist workflow result JSON.

## Guardrail Summary

- Invalid payloads are blocked early.
- Missing data triggers human completion loop.
- Approval is required before protected actions.
- Results are validated before success is returned.
