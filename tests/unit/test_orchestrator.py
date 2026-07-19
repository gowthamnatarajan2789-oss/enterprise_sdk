"""Tests for the orchestrator module"""
import pytest
from platform_etl.orchestrator import Orchestrator, OrchestratorStatus


class TestOrchestrator:
    """Test cases for Orchestrator class"""
    
    def test_orchestrator_initialization(self):
        """Test orchestrator initialization"""
        orchestrator = Orchestrator(name="test-orchestrator")
        assert orchestrator.name == "test-orchestrator"
        assert orchestrator.status == OrchestratorStatus.IDLE
        assert len(orchestrator.agents) == 0
        assert len(orchestrator.workflows) == 0
    
    def test_register_agent(self):
        """Test agent registration"""
        orchestrator = Orchestrator()
        mock_agent = {"name": "test-agent", "type": "planner"}
        orchestrator.register_agent("test-agent", mock_agent)
        assert "test-agent" in orchestrator.agents
        assert orchestrator.agents["test-agent"] == mock_agent
    
    def test_register_workflow(self):
        """Test workflow registration"""
        orchestrator = Orchestrator()
        
        class MockWorkflow:
            def execute(self, **kwargs):
                return {"status": "completed"}
        
        workflow = MockWorkflow()
        orchestrator.register_workflow("test-workflow", workflow)
        assert "test-workflow" in orchestrator.workflows
    
    def test_execute_workflow(self):
        """Test workflow execution"""
        orchestrator = Orchestrator()
        
        class MockWorkflow:
            def execute(self, **kwargs):
                return {"status": "completed", "result": "success"}
        
        workflow = MockWorkflow()
        orchestrator.register_workflow("test-workflow", workflow)
        
        result = orchestrator.execute("test-workflow")
        assert result["status"] == "completed"
        assert result["result"] == "success"
        assert orchestrator.status == OrchestratorStatus.COMPLETED
    
    def test_execute_nonexistent_workflow(self):
        """Test execution of non-existent workflow"""
        orchestrator = Orchestrator()
        with pytest.raises(ValueError, match="Workflow 'nonexistent' not found"):
            orchestrator.execute("nonexistent")
    
    def test_get_status(self):
        """Test get status method"""
        orchestrator = Orchestrator()
        assert orchestrator.get_status() == "idle"
    
    def test_execution_history(self):
        """Test execution history tracking"""
        orchestrator = Orchestrator()
        
        class MockWorkflow:
            def execute(self, **kwargs):
                return {"status": "completed"}
        
        workflow = MockWorkflow()
        orchestrator.register_workflow("test-workflow", workflow)
        orchestrator.execute("test-workflow")
        
        history = orchestrator.get_execution_history()
        assert len(history) == 1
        assert history[0]["workflow"] == "test-workflow"
        assert history[0]["status"] == "completed"
