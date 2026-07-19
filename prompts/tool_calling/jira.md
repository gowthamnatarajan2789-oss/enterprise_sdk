# Jira MCP Tool-Calling Prompt

Tools:
- tool_create_issue
- tool_get_issue_status
- tool_transition_issue_by_name
- tool_add_comment

Usage Pattern:
1. Check issue status.
2. If missing and allowed, create issue.
3. Transition to In Progress after PR opens.
4. Transition to Done after merge.
5. Add summary comment with merge SHA.

Input Contract:
- jira_key
- project_key (for issue creation)
- summary
- transition_name
- comment

Validation:
- Transition name must exist before applying.
- Stop and return actionable error when transition is unavailable.
