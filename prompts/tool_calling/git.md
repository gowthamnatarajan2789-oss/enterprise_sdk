# Git MCP Tool-Calling Prompt

Tools:
- tool_get_current_branch
- tool_create_branch
- tool_commit_paths
- tool_push_branch

Usage Pattern:
1. Create feature branch from master/main.
2. Commit generated config and related docs.
3. Push branch and capture branch name.

Input Contract:
- branch_name
- paths
- commit_message
- remote

Validation:
- Branch must start with feature/ for delivery workflows.
- Commit message should include Jira key.
