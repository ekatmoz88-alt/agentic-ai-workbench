# Agentic AI Workbench

A modular platform for coordinating specialized AI agents on software and documentation tasks.

## Current implementation

The FastAPI backend runs five specialist agents in sequence: Analyst, Architect, Developer, Technical Writer, and QA. Each agent has its own system instruction and receives the relevant outputs from earlier agents.

The application supports three modes:
- **Deterministic demo:** no model calls and no API key required.
- **Local Ollama:** run an open model on your own computer through the OpenAI-compatible local API. No paid API key is required.
- **Remote LLM API:** configure a provider key, base URL, and model. Remote usage may cost money.

## Run locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

Open the API explorer at http://127.0.0.1:8000/docs.

## Enable local Ollama (optional)

Install Ollama and download a model. Then set these values in `backend/.env`:

```env
LLM_API_KEY=
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:0.5b
LLM_TIMEOUT_SECONDS=120
```

The local adapter uses a placeholder token accepted by Ollama's OpenAI-compatible endpoint; no paid API key is sent. Model speed depends on computer hardware. For Linux installation, see https://ollama.com/download/linux.

## Agent team

| Agent | Responsibility |
|---|---|
| Analyst | Requirements, assumptions, constraints, acceptance criteria |
| Architect | Components, interfaces, data flow, risks |
| Developer | Implementation plan and tests (does not execute generated code) |
| Technical Writer | Accurate Markdown documentation |
| QA | Reviews agent outputs and reports PASS or NEEDS_WORK |

## Safety and current limitations

- No secret is committed to this repository.
- LLM output is untrusted data and is not executed.
- The current workflow is synchronous and in-memory; durable shared memory and run history are not implemented yet.
- Agent-to-agent communication currently happens through typed workflow artifacts, not free-form conversations.
- QA reviews submitted artifacts; it does not prove that a product has been implemented correctly.
- Automatic Developer ↔ QA repair loops and the monitoring frontend are planned, not implemented.

See [architecture](docs/architecture.md) and [roadmap](docs/roadmap.md).
