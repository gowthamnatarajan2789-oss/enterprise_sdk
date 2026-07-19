# Workflow Guide

## Overview
The repository ships with a four-step automation workflow that:

1. creates a Jira tracking task,
2. generates YAML through the Databricks LLM endpoint,
3. publishes the YAML update through a GitHub pull request, and
4. closes the Jira tracking task.

## Step references
- [Step 1: Jira Initialization](../agents/step1/README.md)
- [Step 2: Databricks LLM Generation](../agents/step2/README.md)
- [Step 3: GitHub PR Creation](../agents/step3/README.md)
- [Step 4: Jira Closeout](../agents/step4/README.md)

## Repository conventions
- Agent docs belong under `docs/agents/`.
- Workflow guide docs belong under `docs/workflows/`.
- Skills are stored under `skills/` with one `SKILL.md` file per workflow action.
- Guardrails follow the YAML pattern under `guardrails/`.
