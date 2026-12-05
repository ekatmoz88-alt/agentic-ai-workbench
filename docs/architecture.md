# Architecture

## Current implementation

The backend is a FastAPI application with a deterministic, sequential multi-agent workflow. The `POST /api/v1/workflows/run` endpoint accepts a task and invokes the orchestrator.

## Current workflow

```mermaid
flowchart TD
    U[User task] --> O[Orchestrator]
    O --> A[Analyst]
    A -->|Requirements artifact| R[Architect]
    R -->|Architecture artifact| D[Developer]
    D -->|Implementation plan| W[Technical Writer]
    A --> W
    W -->|Documentation artifact| Q[QA]
    Q --> F[Workflow response]
```

Each agent receives the outputs it needs from earlier agents. The API returns each agent's status, summary, and artifacts as structured JSON.

## Agent responsibilities

- **Analyst:** converts the task into an initial requirement set.
- **Architect:** prepares a high-level solution structure from the task and requirements.
- **Developer:** prepares an implementation plan. It does not execute or write code.
- **Technical Writer:** creates a Markdown handoff document from the task and upstream artifacts.
- **QA:** checks that required upstream agent results are present and reports workflow validation.

## Component boundaries

- **API layer:** validates requests and returns typed responses.
- **Orchestrator:** owns the sequence and passes outputs between agents.
- **Agent classes:** implement specialist behavior behind small Python methods.
- **Contracts:** define validated request, result, and workflow response models.
- **Future persistence:** will store projects, tasks, runs, events, and outputs.
- **Future provider adapters:** will isolate vendor-specific LLM APIs from agent logic.

## Safety boundaries

1. Agent output is untrusted input.
2. Generated code is stored as text and is never executed by the orchestration service.
3. External actions require explicit permissions and, where appropriate, human approval.
4. Secrets are supplied through environment variables and never committed.
5. The current mock agents do not call external services.

## Current limitations

- Workflow execution is synchronous and in-memory.
- No workflow history is persisted.
- Agent behavior is deterministic Python logic, not an LLM.
- QA checks handoff completeness, not software correctness.
- The developer agent produces a plan, not executable code.

## Next architecture step

Add persistence and workflow run history, then introduce an LLM provider interface with structured-output validation, timeouts, retries, and explicit cost controls.
