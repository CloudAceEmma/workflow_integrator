import httpx
from typing import Any, Dict
from .base import WorkflowClient, WorkflowConfig


class N8nClient(WorkflowClient):
    """Client for calling n8n workflows via Webhook."""

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["X-N8N-API-KEY"] = self.config.api_key

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(
                self.config.base_url, json=payload, headers=headers
            )
            response.raise_for_status()
            return response.json()
