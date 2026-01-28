from typing import Any, Dict, Literal, Optional, TypedDict

from langgraph.graph import END, StateGraph

from .base import WorkflowConfig
from .copilot import CopilotStudioClient
from .langdock import LangdockClient
from .n8n import N8nClient


class AgentState(TypedDict):
    """State for the workflow graph."""

    target: Literal["n8n", "copilot", "langdock"]
    payload: Dict[str, Any]
    result: Optional[Dict[str, Any]]
    error: Optional[str]


class WorkflowOrchestrator:
    def __init__(
        self,
        n8n_config: Optional[WorkflowConfig] = None,
        copilot_config: Optional[WorkflowConfig] = None,
        langdock_config: Optional[WorkflowConfig] = None,
    ):

        self.n8n_client = N8nClient(n8n_config) if n8n_config else None
        self.copilot_client = (
            CopilotStudioClient(copilot_config) if copilot_config else None
        )
        self.langdock_client = (
            LangdockClient(langdock_config) if langdock_config else None
        )

    async def call_n8n(self, state: AgentState) -> AgentState:
        if not self.n8n_client:
            return {**state, "error": "N8n client not configured"}
        try:
            result = await self.n8n_client.execute(state["payload"])
            return {**state, "result": result}
        except Exception as e:
            return {**state, "error": str(e)}

    async def call_copilot(self, state: AgentState) -> AgentState:
        if not self.copilot_client:
            return {**state, "error": "Copilot client not configured"}
        try:
            result = await self.copilot_client.execute(state["payload"])
            return {**state, "result": result}
        except Exception as e:
            return {**state, "error": str(e)}

    async def call_langdock(self, state: AgentState) -> AgentState:
        if not self.langdock_client:
            return {**state, "error": "Langdock client not configured"}
        try:
            result = await self.langdock_client.execute(state["payload"])
            return {**state, "result": result}
        except Exception as e:
            return {**state, "error": str(e)}

    def route(self, state: AgentState) -> str:
        return state["target"]

    def build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("n8n", self.call_n8n)
        workflow.add_node("copilot", self.call_copilot)
        workflow.add_node("langdock", self.call_langdock)

        workflow.set_conditional_entry_point(
            self.route, {"n8n": "n8n", "copilot": "copilot", "langdock": "langdock"}
        )

        workflow.add_edge("n8n", END)
        workflow.add_edge("copilot", END)
        workflow.add_edge("langdock", END)

        return workflow.compile()
