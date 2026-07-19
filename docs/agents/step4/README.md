# Step 4: Jira Closeout

## Summary
Close the originating Jira tracking issue after the GitHub PR has been opened successfully.

## Responsibilities
- Determine an appropriate transition to done/completed.
- Apply the Jira transition.
- Emit the final notification email.
- Remove the workflow state file after successful closure.

## Inputs
- `jira_issue_key` and `pr_url` in the workflow state.

## Outputs
- The Jira task is marked complete.
- The pipeline state is cleared after successful closeout.

## Guardrails
- Do not close the task without a valid issue key and PR reference.
- Do not force a transition that is not supported by the board workflow.
- Treat transition errors as operational failures.
