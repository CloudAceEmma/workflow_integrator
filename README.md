# Workflow Integrator

A Python library designed to unify and orchestrate interactions with various workflow automation platforms including **n8n**, **Microsoft Copilot Studio**, and **Langdock**. This project utilizes [LangGraph](https://github.com/langchain-ai/langgraph) to manage the state and routing of workflow execution.

## Features

- **Multi-Platform Support**: dedicated clients for:
  - n8n (Webhooks)
  - Microsoft Copilot Studio (HTTP Triggers)
  - Langdock
- **Orchestration**: Uses a state graph to route requests to the appropriate service.
- **Asyncio**: Built with `httpx` for efficient asynchronous HTTP requests.
- **Type Safety**: Uses `pydantic` for configuration and typed dictionaries for state management.

## Prerequisites

- Python >= 3.13
- [uv](https://github.com/astral-sh/uv) (for dependency management)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

## Configuration

Copy the example environment file and add your specific webhook URLs and API keys:

```bash
cp .env.example .env
```

Edit `.env`:

```ini
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/...
N8N_API_KEY=your-optional-key

COPILOT_URL=https://your-copilot-endpoint...
COPILOT_API_KEY=your-optional-key

LANGDOCK_URL=https://api.langdock.com/...
LANGDOCK_API_KEY=your-optional-key
```

## Usage

### Running the Demo

A demonstration script `main.py` is provided to show how to initialize the orchestrator and invoke different workflows.

```bash
uv run main.py
```

### Library Usage

You can import the `WorkflowOrchestrator` into your own application:

```python
from workflow_integrator import WorkflowOrchestrator, WorkflowConfig, AgentState

# Configure clients
n8n_config = WorkflowConfig(base_url="https://...")

# Initialize Orchestrator
orchestrator = WorkflowOrchestrator(n8n_config=n8n_config)
app = orchestrator.build_graph()

# Invoke
state = {
    "target": "n8n",
    "payload": {"some": "data"},
    "result": None,
    "error": None
}
final_state = await app.ainvoke(state)
print(final_state["result"])
```

## Development

### Running Tests

Unit tests are written using `pytest` and `pytest-mock`.

```bash
PYTHONPATH=. uv run pytest
```

## Project Structure

```
.
├── main.py                 # Demo application
├── pyproject.toml          # Project configuration and dependencies
├── tests/                  # Unit tests
│   └── test_integration.py
└── workflow_integrator/    # Library source code
    ├── base.py             # Abstract base classes
    ├── copilot.py          # Microsoft Copilot Studio client
    ├── graph.py            # LangGraph orchestrator
    ├── langdock.py         # Langdock client
    └── n8n.py              # n8n client
```
