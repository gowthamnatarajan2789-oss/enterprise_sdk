---
name: step1-jira-init
description: Initialize the Jira tracking issue for the YAML generation workflow.
---

## Skill
Use this skill to create and persist the task that anchors the operational pipeline run.

### Responsibilities
- Create the Jira tracking issue.
- Record the issue key in the workflow state.
- Notify the operator of the outcome.

### Constraints
- Require valid Jira credentials.
- Fail fast on API or authentication errors.
- Avoid duplicate issue creation for an active run.
