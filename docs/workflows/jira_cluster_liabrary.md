# Flow: jira_cluster_liabrary

## Purpose

Compatibility alias for jira_cluster_delivery. Use this only when existing clients depend on the aliased flow name.

## Flow Diagram

```mermaid
flowchart LR
    A[jira_cluster_liabrary] --> B[Delegates to jira_cluster_delivery]
    B --> C[Execute same guardrails and MCP orchestration]
    C --> D[Return same output schema]
```

## Steps To Run

1. Use the same setup as jira_cluster_delivery.
2. Import alias workflow class JiraClusterLiabraryWorkflow when needed.
3. Pass the same payload and MCP client configuration.
4. Validate output exactly as jira_cluster_delivery.
