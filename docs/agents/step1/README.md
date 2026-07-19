# Step 1: Jira Initialization

## Summary
Initialize the Jira tracking issue that anchors the Databricks YAML generation workflow.

## Responsibilities
- Create the Jira task for the automation run.
- Capture the returned issue key in workflow state.
- Send a status email for the initialization result.

## Inputs
- Runtime configuration for Jira credentials and project key.
- The workflow runner’s execution context.

## Outputs
- `jira_issue_key` is persisted to the pipeline state file.
- A notification is emitted to the configured operator email address.

## Guardrails
- Never create a duplicate task for an already active workflow run.
- Treat authentication or API failures as fatal.
- Keep secrets out of documentation and logs.
