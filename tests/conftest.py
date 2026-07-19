"""Pytest configuration and fixtures"""
import pytest
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def mock_config():
    """Fixture for mock configuration"""
    return {
        "app_name": "enterprise_sdk",
        "environment": "test",
        "debug": False,
    }


@pytest.fixture
def mock_agent():
    """Fixture for mock agent"""
    return {
        "name": "test-agent",
        "type": "planner",
        "status": "ready"
    }


@pytest.fixture
def mock_workflow():
    """Fixture for mock workflow"""
    class MockWorkflow:
        def __init__(self):
            self.name = "test-workflow"
            self.status = "pending"
        
        def execute(self, **kwargs):
            return {
                "status": "completed",
                "result": "success",
                "workflow": self.name
            }
    
    return MockWorkflow()

