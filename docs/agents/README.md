# Agents Guide

## Overview

This directory contains agent-facing guidance for workflow automation and orchestration.

## Step Documentation

- [Step 1: Jira Initialization](step1/README.md)
- [Step 2: Databricks LLM Generation](step2/README.md)
- [Step 3: GitHub PR Creation](step3/README.md)
- [Step 4: Jira Closeout](step4/README.md)

## Lifecycle Agents For Jira -> Cluster Config -> PR -> Done

Use this role sequence for requests like KAN-32, KAN-33, and similar delivery tasks.

1. Planner agent
- Validates ticket input, environment, and required cluster parameters.
- Produces execution plan and handoff payload.

2. Engineer agent
- Generates cluster config file at `configs/clusters/<jira-key-lower>.yaml`.
- Creates branch `feature/<jira-key-lower>-cluster-config`.
- Commits generated file with a ticket-linked commit message.

3. Reviewer agent
- Checks naming conventions, Spark/runtime compatibility, autoscaling bounds, and tags.
- Approves or requests changes before PR creation.

4. Deployment agent
- Creates pull request and includes Jira link in PR body.
- Updates Jira transition to In Progress when PR is opened.

5. Governance agent
- Verifies audit fields (`created_by`, `created_at`, environment tags).
- Confirms branch and PR metadata are traceable to the Jira ticket.

6. Documentation agent
- Emits execution summary (ticket, file path, PR URL, merge SHA, final status).

## Required Inputs

- Jira key (example: KAN-33)
- Cluster name
- Runtime version
- Worker node types (driver + worker)
- Autoscale min/max
- Environment tag (dev/staging/prod)
- Cost center/team tags

## Required Outputs

- Generated cluster YAML
- PR URL
- Merge commit SHA
- Jira status transitions: To Do -> In Progress -> Done

## Failure Handling

- Jira create/update failure: stop workflow and emit actionable error.
- Git push/PR failure: retry once, then escalate.
- Invalid cluster parameters: fail fast with validation details.
