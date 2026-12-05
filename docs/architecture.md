# Architecture

## Current implementation

The backend is a FastAPI application with a synchronous, sequential workflow exposed at `POST /api/v1/workflows/run`.

## Workflow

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

## LLM integration

- `LLMProvider` is a small provider interface.
- `OpenAICompatibleProvider` calls the chat-completions API using httpx.
- `build_llm_provider` enables a remote provider when a real `LLM_API_KEY` is configured.
- A local Ollama endpoint at `http://localhost:11434/v1` is supported without a paid API key; the adapter supplies a placeholder token that the local Ollama server ignores.
- With no key and the default remote URL, deterministic demo mode is used.
- `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_TIMEOUT_SECONDS` are configurable through environment variables.
- Each specialist has a separate system prompt in `app/agents/prompts.py`.
- Provider errors are not silently converted into mock success; an upstream provider failure is surfaced by the API.

## Agent responsibilities

- **Analyst:** requirements, assumptions, constraints, open questions, acceptance criteria.
- **Architect:** components, responsibilities, interfaces, data flow, risks.
- **Developer:** implementation plan and tests; generated code is not executed.
- **Technical Writer:** accurate documentation based on upstream artifacts.
- **QA:** reviews the submitted artifacts and reports PASS or NEEDS_WORK.

## Component boundaries

- **API layer:** validates requests and returns typed responses.
- **Orchestrator:** owns execution order and passes artifacts between agents.
- **Agent classes:** implement specialist behavior using the configured provider or deterministic fallback.
- **Provider adapter:** isolates the chat-completions HTTP contract from agent logic.
- **Prompt registry:** defines one role-specific system instruction per agent.
- **Contracts:** define validated request, result, and workflow response models.

## Safety boundaries

1. Agent output is untrusted input.
2. Generated code is stored as text and is never executed by the orchestration service.
3. External actions require explicit permissions and, where appropriate, human approval.
4. Secrets are supplied through environment variables and never committed.
5. Provider failures are surfaced; they do not silently fall back to fabricated AI output.
6. QA's PASS verdict applies to the submitted artifacts, not to an unexecuted software implementation.

## Current limitations

- Workflow execution is synchronous and in-memory.
- No shared persistent memory or workflow history exists yet.
- Agent handoffs use typed artifacts; there is no conversational message bus.
- No automatic QA repair loop exists yet.
- No monitoring frontend exists yet.
- The developer agent proposes changes but does not modify repository files.

## Next steps

1. Persist workflow runs, agent messages, and artifacts.
2. Add explicit message contracts and clarification requests.
3. Add a bounded QA → Developer correction loop.
4. Build a web dashboard for workflow state, agent outputs, and review findings.
