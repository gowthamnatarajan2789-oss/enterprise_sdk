# Guardrails Guide

## Purpose

Guardrails enforce policy checks before and after workflow execution to prevent unsafe, incomplete, or non-compliant automation.

## Implemented Guardrails

1. Workflow Guardrails
- File: src/platform_etl/guardrails/workflow_guardrails.py
- Validates Jira-key format, environment tags, autoscale limits, branch naming, and result completeness.

2. Bronze Guardrails
- File: src/platform_etl/guardrails/bronze_guardrails.py
- Validates bronze workflow intake fields, allowed source/load/schema values, and result contract.

## Integration Points

- JiraClusterDeliveryWorkflow executes guardrails before payload use and before final success return.
- BronzeLayerWorkflow executes guardrails before generation and before final success return.

## Human Loop Relationship

Guardrails and human loop are complementary:
- HumanLoopCoordinator fills missing data and obtains approvals.
- Guardrails enforce hard policy boundaries.

## Extension Pattern

To add guardrails for a new flow:
1. Create a policy dataclass with allowed ranges/formats.
2. Implement validate_payload and validate_result methods.
3. Inject guardrail class into workflow constructor.
4. Add unit tests for pass/fail cases.
