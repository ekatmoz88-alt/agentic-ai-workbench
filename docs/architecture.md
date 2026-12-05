# Architecture

## Current implementation

The backend is a small FastAPI application. It exposes a health endpoint and a read-only agent registry. Agent entries are currently **mock definitions**; they do not call language models or execute tasks.

## Planned workflow

```mermaid
flowchart TD
    U[User request] --> O[Orchestrator]
    O --> A[Analyst]
    A --> H{Requirements approved?}
    H -->|No| A
    H -->|Yes| R[Architect]
    R --> D[Developer]
    D --> W[Technical Writer]
    W --> Q[QA]
    Q --> G{Checks passed?}
    G -->|No| D
    G -->|Yes| O
    O --> U
```

## Component boundaries

- **API layer:** validates requests and returns typed responses.
- **Orchestrator:** owns workflow state and agent sequencing.
- **Agent adapters:** implement a common interface for specialist agents.
- **Persistence:** stores projects, tasks, runs, events, and outputs.
- **Provider adapters:** isolate vendor-specific LLM APIs from agent logic.

## Safety boundaries

1. Agent output is untrusted input.
2. Generated code is stored as text and is never executed by the orchestration service.
3. External actions require explicit permissions and, where appropriate, human approval.
4. Secrets are supplied through environment variables and never committed.
5. Every workflow step records status, timestamps, and errors.

## Next architecture step

Introduce Pydantic contracts for tasks, agent messages, workflow runs, and agent results before adding model-provider integrations.
