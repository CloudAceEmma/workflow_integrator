import httpx
import pytest

from workflow_integrator import (
    CopilotStudioClient,
    LangdockClient,
    N8nClient,
    WorkflowConfig,
    WorkflowOrchestrator,
)


@pytest.fixture
def config():
    return WorkflowConfig(base_url="https://test.com", api_key="secret")


@pytest.mark.asyncio
async def test_n8n_client(config, mocker):
    mock_response = httpx.Response(
        200, json={"status": "ok"}, request=httpx.Request("POST", "https://test.com")
    )
    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    client = N8nClient(config)
    result = await client.execute({"foo": "bar"})

    assert result == {"status": "ok"}
    mock_post.assert_called_once()
    args, kwargs = mock_post.call_args
    assert args[0] == "https://test.com"
    assert kwargs["json"] == {"foo": "bar"}
    assert kwargs["headers"]["X-N8N-API-KEY"] == "secret"


@pytest.mark.asyncio
async def test_langdock_client(config, mocker):
    mock_response = httpx.Response(
        200, json={"data": "test"}, request=httpx.Request("POST", "https://test.com")
    )
    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    client = LangdockClient(config)
    result = await client.execute({"q": "a"})

    assert result == {"data": "test"}
    assert mock_post.call_args[1]["headers"]["Authorization"] == "Bearer secret"


@pytest.mark.asyncio
async def test_copilot_client(config, mocker):
    mock_response = httpx.Response(
        200, json={"reply": "hi"}, request=httpx.Request("POST", "https://test.com")
    )
    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    client = CopilotStudioClient(config)
    result = await client.execute({"msg": "hi"})

    assert result == {"reply": "hi"}
    assert mock_post.call_args[1]["headers"]["Authorization"] == "Bearer secret"


@pytest.mark.asyncio
async def test_orchestrator_routing_n8n(mocker):
    mock_response = httpx.Response(
        200, json={"source": "n8n"}, request=httpx.Request("POST", "https://n8n.com")
    )
    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    config = WorkflowConfig(base_url="https://n8n.com")
    orch = WorkflowOrchestrator(
        n8n_config=config, copilot_config=config, langdock_config=config
    )
    app = orch.build_graph()

    state = {"target": "n8n", "payload": {"val": 1}, "result": None, "error": None}

    final = await app.ainvoke(state)

    assert final["result"] == {"source": "n8n"}
    assert mock_post.call_args[0][0] == "https://n8n.com"


@pytest.mark.asyncio
async def test_orchestrator_routing_copilot(mocker):
    mock_response = httpx.Response(
        200,
        json={"source": "copilot"},
        request=httpx.Request("POST", "https://copilot.com"),
    )
    mock_post = mocker.patch("httpx.AsyncClient.post", return_value=mock_response)

    config = WorkflowConfig(base_url="https://copilot.com")
    orch = WorkflowOrchestrator(
        n8n_config=config, copilot_config=config, langdock_config=config
    )
    app = orch.build_graph()

    state = {"target": "copilot", "payload": {}, "result": None, "error": None}

    final = await app.ainvoke(state)
    assert final["result"] == {"source": "copilot"}
    assert mock_post.call_args[0][0] == "https://copilot.com"


@pytest.mark.asyncio
async def test_orchestrator_missing_config():
    # Only configure n8n
    orch = WorkflowOrchestrator(n8n_config=WorkflowConfig(base_url="..."))
    app = orch.build_graph()

    state = {"target": "langdock", "payload": {}, "result": None, "error": None}

    final = await app.ainvoke(state)
    assert final["error"] == "Langdock client not configured"
