# Roadmap

## Stage 0 — Foundation

- [x] Define product goal and agent responsibilities.
- [x] Create repository structure and FastAPI application.
- [x] Add health endpoint.
- [x] Add mock specialist-agent registry.
- [x] Add starter backend tests.

## Stage 1 — Typed workflow core

- [ ] Define task, agent input/output, workflow, and event schemas.
- [ ] Implement orchestrator state machine.
- [ ] Add a mock end-to-end workflow.
- [ ] Add unit tests for transitions and failures.

## Stage 2 — Persistence and projects

- [ ] Add PostgreSQL and SQLAlchemy models.
- [ ] Add Alembic migrations.
- [ ] Add project and task CRUD endpoints.
- [ ] Persist workflow runs and agent outputs.

## Stage 3 — Real agent providers

- [ ] Define provider interface.
- [ ] Add one LLM provider adapter.
- [ ] Add timeouts, retries, token/cost tracking, and structured-output validation.
- [ ] Keep provider secrets outside the repository.

## Stage 4 — Frontend

- [ ] Create Next.js application.
- [ ] Add project dashboard and task submission.
- [ ] Visualize workflow stages and agent outputs.
- [ ] Add approval and retry controls.

## Stage 5 — Quality and deployment

- [ ] Add integration tests and CI.
- [ ] Add Docker Compose for local development.
- [ ] Add observability and audit events.
- [ ] Document deployment and operations.
