import httpx
from typing import Any, Dict
from .base import WorkflowClient


class CopilotStudioClient(WorkflowClient):
    """
    Client for calling Microsoft Copilot Studio workflows.

    This implementation assumes an HTTP Trigger pattern (e.g., via Power Automate
    or a generic HTTP endpoint exposed by the bot/agent).
    """

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            # Often MS flows use a signature or specific header, but Bearer is standard
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(
                self.config.base_url, json=payload, headers=headers
            )
            response.raise_for_status()
            return response.json()
