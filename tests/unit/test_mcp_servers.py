"""Unit tests for MCP server wrappers."""

from platform_etl.mcp_servers.databricks import DatabricksMCPServer
from platform_etl.mcp_servers.github import GitMCPServer
from platform_etl.mcp_servers.jira import JiraMCPServer


class JiraStubConnector:
    def create_issue(self, **kwargs):
        return {"key": "KAN-40", "kwargs": kwargs}

    def get_issue_status(self, issue_key):
        return "To Do"

    def transition_issue_by_name(self, issue_key, transition_name):
        return None

    def add_comment(self, issue_key, comment):
        return {"id": "1", "body": comment}


class DatabricksStubConnector:
    def create_cluster(self, payload):
        return {"cluster_id": "abc", "payload": payload}

    def get_cluster_state(self, cluster_id):
        return "RUNNING"

    def run_job_now(self, job_id, notebook_params=None):
        return {"run_id": 101, "job_id": job_id, "notebook_params": notebook_params}

    def get_run_lifecycle_state(self, run_id):
        return "TERMINATED"


class GitStubConnector:
    def current_branch(self):
        return "feature/kan-40-cluster-config"

    def create_branch(self, branch_name, checkout=True):
        return None

    def add_paths(self, paths):
        return None

    def commit(self, message):
        return "abc123"

    def push(self, remote="origin", branch=""):
        return None


def test_jira_mcp_server_tools():
    server = JiraMCPServer(connector=JiraStubConnector())

    created = server.tool_create_issue(project_key="KAN", summary="test")
    status = server.tool_get_issue_status("KAN-40")
    transitioned = server.tool_transition_issue_by_name("KAN-40", "In Progress")
    commented = server.tool_add_comment("KAN-40", "linked")

    assert created["key"] == "KAN-40"
    assert status == {"issue_key": "KAN-40", "status": "To Do"}
    assert transitioned["result"] == "ok"
    assert commented["issue_key"] == "KAN-40"


def test_databricks_mcp_server_tools():
    server = DatabricksMCPServer(connector=DatabricksStubConnector())

    created = server.tool_create_cluster({"cluster_name": "x"})
    cluster_state = server.tool_get_cluster_state("abc")
    run_result = server.tool_run_job_now(1, {"k": "v"})
    run_state = server.tool_get_run_lifecycle_state(101)

    assert created["cluster_id"] == "abc"
    assert cluster_state["state"] == "RUNNING"
    assert run_result["run_id"] == 101
    assert run_state["life_cycle_state"] == "TERMINATED"


def test_git_mcp_server_tools():
    server = GitMCPServer(connector=GitStubConnector())

    branch = server.tool_get_current_branch()
    created = server.tool_create_branch("feature/kan-40-cluster-config")
    commit = server.tool_commit_paths(["configs/clusters/kan-40.yaml"], "feat(KAN-40): add config")
    pushed = server.tool_push_branch(remote="origin", branch="feature/kan-40-cluster-config")

    assert branch["branch"].startswith("feature/")
    assert created["result"] == "ok"
    assert commit["commit_sha"] == "abc123"
    assert pushed["result"] == "ok"
