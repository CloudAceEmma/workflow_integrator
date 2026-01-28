from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel


class WorkflowConfig(BaseModel):
    """Configuration for a workflow client."""

    base_url: str
    api_key: Optional[str] = None
    timeout: float = 30.0


class WorkflowClient(ABC):
    """Abstract base class for workflow clients."""

    def __init__(self, config: WorkflowConfig):
        self.config = config

    @abstractmethod
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the workflow with the given payload.

        Args:
            payload: The data to send to the workflow.

        Returns:
            The result from the workflow.
        """
        pass
