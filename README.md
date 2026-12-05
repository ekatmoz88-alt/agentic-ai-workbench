# Agentic AI Workbench

A modular platform for coordinating AI agents that collaborate on software and documentation tasks.

## Goal

Turn a user request into a controlled workflow: clarify requirements, design a solution, implement changes, document them, and verify the result. A central orchestrator assigns work to specialized agents and collects their outputs.

## Initial agent team

| Agent | Responsibility | Expected output |
|---|---|---|
| Orchestrator | Plans and coordinates the workflow | Task plan and execution status |
| Analyst | Converts a request into clear requirements | Requirements and acceptance criteria |
| Architect | Designs components and interfaces | Architecture proposal |
| Developer | Implements approved changes | Code changes |
| Technical Writer | Produces user and API documentation | Markdown / OpenAPI documentation |
| QA | Checks requirements and implementation | Test report and findings |

## MVP scope

1. Create and store projects and tasks.
2. Submit a task to the orchestrator.
3. Build a workflow from specialized agents.
4. Execute agents through explicit, typed interfaces.
5. Store each agent's input, output, status, and errors.
6. Require validation and approval at important workflow steps.

The first version uses deterministic mock agents. Real LLM providers will be added behind provider interfaces after the workflow and safety boundaries are tested.

## Architecture

- **Frontend:** Next.js, React, TypeScript, Tailwind CSS.
- **Backend:** Python, FastAPI, Pydantic.
- **Persistence:** PostgreSQL with SQLAlchemy and Alembic.
- **Background execution:** Redis and Celery (later MVP stage).
- **Contracts:** JSON schemas / Pydantic models.
- **Deployment:** Docker Compose.

Generated code is treated as data. The platform must not execute arbitrary code produced by an agent.

## Repository layout

```text
agentic-ai-workbench/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── agents/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── frontend/
├── docs/
│   ├── architecture.md
│   └── roadmap.md
├── .env.example
├── .gitignore
└── README.md
```

## Development status

**Stage 0 — repository foundation.** The architecture and MVP boundaries are defined. Implementation is being built incrementally; a feature is not considered complete until its behavior is tested.

## Principles

- Small, independently testable components.
- Explicit agent roles and input/output contracts.
- Human approval for consequential actions.
- Traceable workflow events and error states.
- No secrets committed to Git.
- No arbitrary execution of generated code.
