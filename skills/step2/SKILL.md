---
name: step2-databricks-llm
description: Generate the YAML artifact by invoking the Databricks LLM endpoint and validating the output.
---

## Skill
Use this skill when the workflow needs a YAML artifact created from the prompt template.

### Responsibilities
- Load the prompt template.
- Submit the request to the Databricks serving endpoint.
- Normalize markdown-wrapped output.
- Validate YAML before persisting it.

### Constraints
- Reject malformed YAML.
- Do not log secrets or tokens.
- Require the Jira issue key to be present in state.
