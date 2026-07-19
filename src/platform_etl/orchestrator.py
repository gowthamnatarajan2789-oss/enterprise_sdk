"""Main orchestrator for the Enterprise SDK"""
from typing import Any, Dict, List, Optional
from enum import Enum


class OrchestratorStatus(str, Enum):
    """Status of orchestrator operations"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class Orchestrator:
    """
    Main orchestrator for managing agent workflows and pipeline execution.
    
    The orchestrator coordinates multiple agents, manages workflow state,
    and handles execution of complex data pipelines.
    """
    
    def __init__(
        self,
        name: str = "default-orchestrator",
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the orchestrator.
        
        Args:
            name: Name of the orchestrator instance
            config: Configuration dictionary for the orchestrator
        """
        self.name = name
        self.config = config or {}
        self.status = OrchestratorStatus.IDLE
        self.agents: Dict[str, Any] = {}
        self.workflows: Dict[str, Any] = {}
        self.execution_history: List[Dict[str, Any]] = []
    
    def register_agent(self, agent_name: str, agent: Any) -> None:
        """
        Register an agent with the orchestrator.
        
        Args:
            agent_name: Unique name for the agent
            agent: Agent instance to register
        """
        self.agents[agent_name] = agent
    
    def register_workflow(self, workflow_name: str, workflow: Any) -> None:
        """
        Register a workflow with the orchestrator.
        
        Args:
            workflow_name: Unique name for the workflow
            workflow: Workflow instance to register
        """
        self.workflows[workflow_name] = workflow
    
    def execute(
        self,
        workflow_name: str,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Execute a registered workflow.
        
        Args:
            workflow_name: Name of the workflow to execute
            **kwargs: Additional parameters for workflow execution
            
        Returns:
            Execution result dictionary
        """
        if workflow_name not in self.workflows:
            raise ValueError(f"Workflow '{workflow_name}' not found")
        
        self.status = OrchestratorStatus.RUNNING
        try:
            workflow = self.workflows[workflow_name]
            result = workflow.execute(**kwargs)
            self.status = OrchestratorStatus.COMPLETED
            self.execution_history.append({
                "workflow": workflow_name,
                "status": "completed",
                "result": result
            })
            return result
        except Exception as e:
            self.status = OrchestratorStatus.FAILED
            self.execution_history.append({
                "workflow": workflow_name,
                "status": "failed",
                "error": str(e)
            })
            raise
    
    def get_status(self) -> str:
        """Get current orchestrator status"""
        return self.status.value
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get execution history"""
        return self.execution_history.copy()

