# Agentic AI Workbench

A modular platform for coordinating specialized AI agents on software and documentation tasks.

## Current implementation

The FastAPI backend runs five specialist agents in sequence: Analyst, Architect, Developer, Technical Writer, and QA. Each agent has its own system instruction and receives the relevant outputs from earlier agents.

An OpenAI-compatible LLM adapter is available. Configure `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` in `backend/.env` to enable real model calls. The same adapter can connect to compatible gateways and local model servers. If no API key is configured, the application uses deterministic demo responses.

## Run locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
# Edit backend/.env and add your LLM_API_KEY
uvicorn app.main:app --reload
```

Open the API explorer at http://127.0.0.1:8000/docs.

## Agent team

| Agent | Responsibility |
|---|---|
| Analyst | Requirements, assumptions, constraints, acceptance criteria |
| Architect | Components, interfaces, data flow, risks |
| Developer | Implementation plan and tests (does not execute generated code) |
| Technical Writer | Accurate Markdown documentation |
| QA | Reviews agent outputs and reports PASS or NEEDS_WORK |

## Safety and current limitations

- The LLM provider is optional; no secret is committed to this repository.
- LLM output is untrusted data and is not executed.
- The current workflow is synchronous and in-memory; there is no durable shared memory or run history yet.
- Agent-to-agent communication currently happens through typed workflow artifacts, not free-form conversations.
- QA reviews submitted artifacts; it does not prove that a product has been implemented correctly.
- Automatic Developer ↔ QA repair loops and the monitoring frontend are planned, not implemented.

## Planned stages

1. LLM provider and specialist instructions.
2. Shared memory and persisted message history.
3. Explicit agent messages and clarification requests.
4. QA → Developer repair loop with bounded retries.
5. Web dashboard for live workflow monitoring.

See [architecture](docs/architecture.md) and [roadmap](docs/roadmap.md).
