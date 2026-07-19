# Workflow Guide

## Flow Catalog

- bronze_layer_workflow: `docs/workflows/bronze_layer_workflow.md`
- jira_cluster_delivery: `docs/workflows/jira_cluster_delivery.md`
- jira_cluster_liabrary: `docs/workflows/jira_cluster_liabrary.md`
- master_mcp_orchestration: `docs/workflows/master_mcp_orchestration.md`

## One-Command Runner

Use `scripts/run_workflow.py` to run any flow via profile + tenant + payload file.

Example:

```bash
python scripts/run_workflow.py \
	--profile bronze-dev-default \
	--tenant tenant-a \
	--payload examples/workflows/bronze_payload.yaml
```

Optional flags:

- `--profile-file` to point at a custom profile YAML.
- `--auto-approve` to auto-approve pending approval flows.
- `--output` to write result JSON to a file.

## Workflow: jira_cluster_delivery

Alias supported: jira_cluster_liabrary

## MCP Architecture Pattern

The workflow is the master controller.

- MCP servers are tool-level executors (Jira, Databricks, Git).
- Tool-calling prompts define how each MCP server should be invoked.
- The master workflow decides order, validation gates, retries, and failure handling.
- Success is reported only after all required tool steps and final Jira state are confirmed.

## Shared Human Loop Contract

Reusable coordinator for all workflows:
- Class: `platform_etl.agents.human_loop.coordinator.HumanLoopCoordinator`
- Hook contract: `HumanLoopHooks`

Common behaviors provided:
1. Merge intake from Jira and interactive sources.
2. Trigger human loop for missing required fields.
3. Enforce explicit approval gating before protected actions (PR/write/deploy).

Related guardrails documentation:
- `src/platform_etl/guardrails/README.md`

Tool-calling prompt locations:
- `prompts/tool_calling/`
- `src/platform_etl/prompts/tool_calling/`

## Configurable Product Mode

`JiraClusterDeliveryWorkflow` supports configurable MCP orchestration through:

- `WorkflowConfig`: enable/disable Jira, Git, Databricks steps per environment.
- `WorkflowMCPClients`: inject MCP tool clients for each tool domain.
- `WorkflowHooks`: optional custom integrations (for PR creation/merge systems).

Recommended product pattern:

1. Initialize MCP clients from environment secrets.
2. Build `WorkflowConfig` per tenant/environment.
3. Execute the master workflow with one normalized payload.
4. Collect unified output for traceability and audit.

Purpose: execute a requirement end-to-end using framework agents and integrations.

### Trigger

Run when a requirement asks for cluster config creation tied to a Jira ticket and GitHub PR lifecycle.

### Steps

1. Validate input payload.
2. Ensure Jira ticket exists (or create it if requested).
3. Generate `configs/clusters/<jira-key-lower>.yaml`.
4. Create feature branch and commit.
5. Open PR and attach Jira URL.
6. Transition Jira to In Progress.
7. Merge PR (squash strategy).
8. Transition Jira to Done.
9. Publish execution summary.

### Input Payload Schema

```yaml
jira_key: KAN-33
cluster_name: data-eng-prod-02
spark_version: 14.3.x-scala2.12
node_type_id: Standard_D4ds_v5
driver_node_type_id: Standard_D4ds_v5
autoscale:
	min_workers: 2
	max_workers: 8
tags:
	team: data-eng
	cost_center: CC-5678
	environment: production
```

### Success Criteria

- YAML file present and valid
- PR opened and merge completed
- Merge SHA captured
- Jira issue linked in PR
- Jira final status is Done

## Legacy Step References

The repository also includes a four-step automation sequence documented under agent step guides:

1. Jira tracking task initialization
2. Databricks LLM-based YAML generation
3. GitHub pull request creation
4. Jira closeout transition

Step links:
- [Step 1: Jira Initialization](../agents/step1/README.md)
- [Step 2: Databricks LLM Generation](../agents/step2/README.md)
- [Step 3: GitHub PR Creation](../agents/step3/README.md)
- [Step 4: Jira Closeout](../agents/step4/README.md)

## Repository Conventions

- Agent docs belong under `docs/agents/`.
- Workflow guide docs belong under `docs/workflows/`.
- Skills are stored under `skills/` with one `SKILL.md` file per workflow action.
- Guardrails are implemented in `src/platform_etl/guardrails/`.
