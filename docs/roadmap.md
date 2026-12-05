# Roadmap

## Stage 0 — Repository and API foundation

- [x] Define product goal and agent responsibilities.
- [x] Create repository structure and FastAPI application.
- [x] Add health endpoint and agent registry.
- [x] Add backend tests and GitHub Actions CI.

## Stage 1 — Typed multi-agent workflow

- [x] Define task and agent result contracts.
- [x] Implement the sequential orchestrator.
- [x] Pass requirements and architecture artifacts between agents.
- [x] Add tests for handoffs and API validation.

## Stage 2 — LLM integration

- [x] Define a provider interface.
- [x] Add an OpenAI-compatible provider adapter.
- [x] Add individual system instructions for five specialist agents.
- [x] Support a local Ollama endpoint without a paid API key.
- [ ] Verify a real end-to-end LLM workflow on the user's computer.
- [ ] Add robust retries, token accounting, and structured-output validation.

## Stage 3 — AI Evaluation Lab

- [x] Define a versioned test suite for evidence handling, contradiction detection, and self-correction.
- [x] Add a local Ollama evaluation runner.
- [x] Save raw model answers and per-check screening results to JSON.
- [x] Add unit tests for the scoring rules and run them in CI.
- [ ] Expand the dataset with API, SOAP, security, tool-use, and multilingual cases.
- [ ] Add a human review interface and model comparison reports.

## Stage 4 — Shared memory and agent communication

- [ ] Add PostgreSQL and SQLAlchemy models.
- [ ] Add Alembic migrations.
- [ ] Persist workflow runs, agent messages, and artifacts.
- [ ] Add explicit agent-to-agent messages and clarification requests.

## Stage 5 — QA correction loop

- [ ] Add bounded QA → Developer repair cycles.
- [ ] Track each finding, proposed fix, and re-check result.
- [ ] Stop after a configured retry limit and request human review when needed.

## Stage 6 — Web application

- [ ] Create the frontend workspace.
- [ ] Add task submission and workflow history.
- [ ] Visualize agent stages, messages, artifacts, and QA findings.
- [ ] Add evaluation run history and model comparison.
- [ ] Add approval and retry controls.

## Safety and scope boundaries

- The Developer agent currently creates an implementation plan; it does not edit or execute generated code.
- Evaluation screening scores are not certification; human review is required.
- LLM output is untrusted and must not be executed automatically.
- Remote model APIs may incur charges. Local Ollama is the no-paid-API-key development path.
