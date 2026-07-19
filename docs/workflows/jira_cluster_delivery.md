# Flow: jira_cluster_delivery

## Purpose

End-to-end delivery flow for Jira ticket driven cluster configuration, Git delivery, and optional Databricks provisioning through MCP tools.

Intake and approval policy:
- Workflow intake can be sourced from Jira and/or interactive tools.
- If intake is incomplete, human loop must provide missing values.
- Human approval is required before PR-related Git actions.

## Flow Diagram

```mermaid
flowchart TD
    A[Receive Payload] --> B[Guardrails Validate Payload]
    B --> C[Generate Cluster YAML]
    C --> D[Guardrails Validate Branch Name]
    D --> E{Human Approval Granted?}
    E -->|No| F[Return pending_approval]
    E -->|Yes| G{MCP Enabled?}
    G -->|Yes| H[Git MCP: branch/commit/push]
    G -->|No| I[Skip MCP Tool Steps]
    H --> J{Databricks Enabled?}
    J -->|Yes| K[Databricks MCP: create cluster/get state]
    J -->|No| L[Skip Databricks]
    K --> M[Create PR Hook]
    L --> M
    I --> M
    M --> N[Jira In Progress Transition]
    N --> O[Merge PR Hook]
    O --> P[Jira Done Transition]
    P --> Q[Guardrails Validate Result]
    Q --> R[Return Summary]
```

## Steps To Run

1. Prepare profile in configs/workflow_profiles.yaml.
2. Set environment variables if needed:
   - WORKFLOW_PROFILE
   - WORKFLOW_PROFILE_FILE
   - WORKFLOW_TENANT
3. Build MCP clients for Jira, Git, and optional Databricks.
4. Create workflow via JiraClusterDeliveryWorkflow.from_profile(...).
5. Execute with normalized payload containing jira_key, cluster config fields, and tags.
6. Review result fields: config_file, branch, git_commit_sha, databricks_cluster_state, jira_status_after.

## Minimal Python Example

```python
from platform_etl.workflows import JiraClusterDeliveryWorkflow, WorkflowMCPClients

workflow = JiraClusterDeliveryWorkflow.from_profile(
    repo_root=".",
    mcp_clients=WorkflowMCPClients(
        jira=jira_mcp_server,
        git=git_mcp_server,
        databricks=databricks_mcp_server,
    ),
)

result = workflow.execute(
    {
        "jira_key": "KAN-38",
        "cluster_name": "data-eng-prod-08",
        "spark_version": "14.3.x-scala2.12",
        "node_type_id": "Standard_D4ds_v5",
        "driver_node_type_id": "Standard_D4ds_v5",
        "autoscale": {"min_workers": 2, "max_workers": 8},
        "tags": {"team": "data-eng", "cost_center": "CC-5678", "environment": "production"},
    }
)
```
