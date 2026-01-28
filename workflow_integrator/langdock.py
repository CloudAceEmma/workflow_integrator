import httpx
from typing import Any, Dict
from .base import WorkflowClient


class LangdockClient(WorkflowClient):
    """Client for calling Langdock workflows."""

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        # Langdock might use Bearer token
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(
                self.config.base_url, json=payload, headers=headers
            )
            response.raise_for_status()
            return response.json()
