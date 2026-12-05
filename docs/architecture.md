# Architecture

## Current implementation

The backend is a FastAPI application with a synchronous, sequential workflow exposed at `POST /api/v1/workflows/run`.

## Agent workflow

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

## AI Evaluation Lab

The `evaluation/` directory is a separate evaluation harness; it does not yet form part of the production workflow API.

- `suite.json` contains versioned Russian test prompts and weighted screening checks.
- `run_local.py` sends prompts to a local Ollama `/api/chat` endpoint and stores raw answers plus check results in a local JSON report.
- `test_scoring.py` tests the evaluator's deterministic scoring rules.
- `initial-qwen-baseline.md` records the first three manually observed Qwen 2.5 1.5B trials.

The current suite tests evidence-vs-observation distinction, contradiction detection, and self-correction. Its regular-expression checks are a first-pass screen only: they can miss correct paraphrases or match words used in an incorrect context. Every run requires human semantic review. A score is not a certification or a general measure of model quality.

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
- **Evaluation harness:** runs an external, versioned benchmark against a local model and records screening results.
- **Contracts:** define validated request, result, and workflow response models.

## Safety boundaries

1. Agent output is untrusted input.
2. Generated code is stored as text and is never executed by the orchestration service.
3. External actions require explicit permissions and, where appropriate, human approval.
4. Secrets are supplied through environment variables and never committed.
5. Provider failures are surfaced; they do not silently fall back to fabricated AI output.
6. QA's PASS verdict applies to the submitted artifacts, not to an unexecuted software implementation.
7. Evaluation reports may contain model output; do not include confidential prompts or sensitive data in the suite.

## Current limitations

- Workflow execution is synchronous and in-memory.
- No shared persistent memory or workflow history exists yet.
- Agent handoffs use typed artifacts; there is no conversational message bus.
- No automatic QA repair loop exists yet.
- No monitoring frontend exists yet.
- The developer agent proposes changes but does not modify repository files.
- The evaluation harness has only three initial scenarios and uses lexical checks plus mandatory human review.

## Next steps

1. Persist workflow runs, agent messages, and artifacts.
2. Add explicit message contracts and clarification requests.
3. Expand evaluation cases and add pairwise/model-version comparison.
4. Add a bounded QA → Developer correction loop.
5. Build a web dashboard for workflow state, agent outputs, and evaluation history.
