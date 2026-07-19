# Step 2: Databricks LLM Generation

## Summary
Generate the YAML artifact by invoking the Databricks serving endpoint with the prompt template.

## Responsibilities
- Load the prompt template from the YAML configuration file.
- Call the Databricks model endpoint.
- Parse and normalize the returned content.
- Validate the result as YAML before caching it.

## Inputs
- `pipeline_state.json` with the Jira issue key.
- `yaml_generation_prompt.yaml` prompt source file.

## Outputs
- `generated_yaml` is written into the workflow state cache.
- The YAML artifact is ready for PR creation in the next step.

## Guardrails
- Reject malformed or non-YAML responses.
- Do not log bearer tokens.
- Preserve the source prompt in its canonical YAML file.
