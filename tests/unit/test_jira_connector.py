"""Unit tests for JiraConnector."""

from platform_etl.connectors import JiraAuth, JiraConnector


class DummyResponse:
    def __init__(self, payload, text="x"):
        self._payload = payload
        self.text = text

    def json(self):
        return self._payload

    def raise_for_status(self):
        return None


class DummySession:
    def __init__(self):
        self.auth = None
        self.headers = {}
        self.calls = []

    def request(self, method, url, timeout, **kwargs):
        self.calls.append((method, url, timeout, kwargs))
        if url.endswith("/rest/api/3/issue/KAN-33"):
            return DummyResponse({"fields": {"status": {"name": "In Progress"}}})
        if url.endswith("/rest/api/3/issue/KAN-33/transitions") and method == "GET":
            return DummyResponse({"transitions": [{"id": "31", "name": "Done"}]})
        return DummyResponse({"ok": True})


def test_get_issue_status_and_transition_lookup():
    connector = JiraConnector(
        JiraAuth(
            base_url="https://example.atlassian.net",
            username="u@example.com",
            api_token="token",
        )
    )
    connector._session = DummySession()

    assert connector.get_issue_status("KAN-33") == "In Progress"
    assert connector.find_transition_id("KAN-33", "Done") == "31"


def test_transition_issue_by_name_raises_when_missing():
    connector = JiraConnector(
        JiraAuth(
            base_url="https://example.atlassian.net",
            username="u@example.com",
            api_token="token",
        )
    )

    class NoTransitionSession(DummySession):
        def request(self, method, url, timeout, **kwargs):
            if url.endswith("/rest/api/3/issue/KAN-44/transitions") and method == "GET":
                return DummyResponse({"transitions": []})
            return DummyResponse({"ok": True})

    connector._session = NoTransitionSession()

    try:
        connector.transition_issue_by_name("KAN-44", "Done")
        raised = False
    except ValueError:
        raised = True

    assert raised
