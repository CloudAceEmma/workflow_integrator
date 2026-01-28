import asyncio
import os

from dotenv import load_dotenv

from workflow_integrator import AgentState, WorkflowConfig, WorkflowOrchestrator

load_dotenv()


async def main():
    print("--- Workflow Integration Demo ---")

    # specific config or defaults for demo purposes
    n8n_conf = WorkflowConfig(
        base_url=os.getenv("N8N_WEBHOOK_URL", "https://n8n.example.com/webhook/test"),
        api_key=os.getenv("N8N_API_KEY"),
    )

    copilot_conf = WorkflowConfig(
        base_url=os.getenv("COPILOT_URL", "https://copilot.example.com/api/trigger"),
        api_key=os.getenv("COPILOT_API_KEY"),
    )

    langdock_conf = WorkflowConfig(
        base_url=os.getenv("LANGDOCK_URL", "https://api.langdock.com/webhook/v1/test"),
        api_key=os.getenv("LANGDOCK_API_KEY"),
    )

    orchestrator = WorkflowOrchestrator(
        n8n_config=n8n_conf, copilot_config=copilot_conf, langdock_config=langdock_conf
    )

    app = orchestrator.build_graph()

    # Demo 1: Call n8n
    print("\n[1] Invoking n8n...")
    state_n8n: AgentState = {
        "target": "n8n",
        "payload": {"message": "Hello n8n", "data": 123},
        "result": None,
        "error": None,
    }

    try:
        final_state = await app.ainvoke(state_n8n)
        print("Result:", final_state)
    except Exception as e:
        print("Execution failed (expected if URLs are fake):", e)

    # Demo 2: Call Langdock
    print("\n[2] Invoking Langdock...")
    state_ld: AgentState = {
        "target": "langdock",
        "payload": {"query": "Summarize this"},
        "result": None,
        "error": None,
    }
    try:
        final_state = await app.ainvoke(state_ld)
        print("Result:", final_state)
    except Exception as e:
        print("Execution failed (expected if URLs are fake):", e)


if __name__ == "__main__":
    asyncio.run(main())
