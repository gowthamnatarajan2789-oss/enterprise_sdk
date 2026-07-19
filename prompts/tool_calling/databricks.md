# Databricks MCP Tool-Calling Prompt

Tools:
- tool_create_cluster
- tool_get_cluster_state
- tool_run_job_now
- tool_get_run_lifecycle_state

Usage Pattern:
1. Create or validate cluster.
2. Verify cluster state is healthy before downstream steps.
3. Optionally trigger run-now for validation jobs.
4. Ensure lifecycle state is acceptable before proceeding.

Input Contract:
- cluster_payload
- cluster_id
- job_id
- notebook_params

Validation:
- Require explicit state checks.
- Block workflow for INTERNAL_ERROR or UNKNOWN states.
