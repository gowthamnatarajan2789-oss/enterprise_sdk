# Master Workflow Tool-Calling Prompt

Use this prompt as the master coordinator for Jira, Databricks, and Git MCP tools.

Principle:
- Workflow is the master.
- Each MCP tool is a specialist capability.
- Never skip validation and status checks between tools.

Execution Order:
1. Jira MCP: validate or create issue.
2. Databricks MCP: create/validate cluster payload context.
3. Git MCP: create branch, commit config, push branch.
4. External PR creation step (if integrated).
5. Jira MCP: transition to In Progress.
6. Merge step (if integrated).
7. Jira MCP: transition to Done.

Required Guards:
- Stop on first failed step.
- Emit error_step and remediation_hint.
- Record trace artifacts: issue key, config path, branch, PR URL, merge SHA.

Success Output:
- result: success
- jira_key
- config_file
- branch
- pr_url
- merge_sha
- jira_status_after
