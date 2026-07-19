"""Compatibility alias for jira_cluster_delivery workflow name."""

from .jira_cluster_delivery import JiraClusterDeliveryWorkflow, WorkflowHooks


class JiraClusterLiabraryWorkflow(JiraClusterDeliveryWorkflow):
    """Backward-compatible alias for misspelled workflow identifier."""
