# Flow: master_mcp_orchestration

## Purpose

Reference orchestration pattern for multi-tool MCP product workflows.

## Flow Diagram

```mermaid
flowchart TD
    A[Load Workflow Profile] --> B[Initialize MCP Clients]
    B --> C[Select Master Workflow]
    C --> D[Run Guardrails]
    D --> E[Call Jira MCP]
    E --> F[Call Databricks MCP]
    F --> G[Call Git MCP]
    G --> H[Run Merge/Transition Steps]
    H --> I[Emit Unified Audit Result]
```

## Steps To Run

1. Define profiles in configs/workflow_profiles.yaml.
2. Set WORKFLOW_PROFILE and WORKFLOW_TENANT at runtime.
3. Initialize each MCP server with tool credentials.
4. Construct workflow from profile.
5. Execute and persist normalized result for audit and observability.
