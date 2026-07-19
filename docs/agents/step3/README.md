# Step 3: GitHub PR Creation

## Summary
Publish the generated YAML in a reviewable pull request.

## Responsibilities
- Write the YAML to the output file.
- Create a branch and commit the YAML update.
- Open a pull request against the configured repository.
- Link the PR URL back to the Jira task.

## Inputs
- Valid `generated_yaml` content from the workflow state.
- GitHub repository and branch configuration.

## Outputs
- A PR URL is produced and persisted in state.
- Jira is updated with a link back to the PR.

## Guardrails
- Never create a PR without validated YAML content.
- Keep the branch and PR naming traceable to the Jira issue key.
- Preserve branch safety and reviewability.
