---
title: "Architecture"
description: "Current architecture of the multi-agent workbench and its verification boundaries."
doc_type: architecture
status: current
updated: 2026-12-11
tags: [agents, workflow, verification]
---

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

## Unified AI verification model

The workbench is the coordinating platform. Verification is a separate layer applied to artifacts produced at different workflow stages.

```mermaid
flowchart TD
    T[User task] --> W[Five-agent workflow]
    W --> A[Typed artifacts]
    A --> Q[Workbench QA]
    A --> D[Deterministic document checks]
    A --> C[Claim and evidence verification]
    Q --> G[Verification Orchestrator]
    D --> G
    C --> G
    G --> R{All required gates satisfied?}
    R -->|Yes| V[Verified result with evidence]
    R -->|No| H[Held: findings and human review]
```

Verification responsibilities:

- **Workflow QA:** reviews requirements, plans, handoffs, and generated documentation for consistency. Its current verdict applies to submitted artifacts; it does not prove that unexecuted code works.
- **Documentation QA:** checks Markdown structure, required YAML Frontmatter, internal and external links, and generated document indexes. These checks are deterministic.
- **AI Claim Verification:** checks factual claims against repository evidence such as a pinned Git commit, file paths, line ranges, blob identifiers, tests, and CI records. Its separate repository is the method and verifier implementation boundary; the workbench integration is not yet implemented.
- **Evaluation Lab:** measures model behavior across repeatable test cases. Evaluation scores are not evidence that an individual output is correct and cannot replace per-artifact verification.

The final decision must be made by deterministic orchestration rules, not copied from an LLM's suggested status. An LLM may propose a status and explain its reasoning; it cannot grant publication permission.

### AI Claim Verification integration boundary

The companion project is [AI Claim Verification](https://github.com/ekatmoz88-alt/ai-claim-verification). Keep its repository independently versioned. Integrate it through a versioned input/output contract rather than copying its source into the workbench.

The intended handoff is:

1. Workbench supplies the claim, evidence references, repository identity, and pinned commit.
2. The verifier returns structured findings, evidence locations, verification status, and policy flags.
3. The workbench validates the response schema and independently applies publication rules.
4. Any blocking condition or insufficient evidence holds the artifact for correction or human review.

**Integration status:** architecture documented; executable adapter and end-to-end integration are not implemented. ACV-METHOD 2.0 must pass its own regression suite before it is treated as a release gate. The current ACV repository's GitHub Actions run #5 passed on commit `09766fd2508ae850de24ee4cac4f827e605d664e`: the K1-K9/I1-I8 unit-test step and the known-good publication-gate fixture both completed successfully. This confirms that run only; it does not mean the Workbench adapter or end-to-end integration exists.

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

## Fail-closed pipeline execution

The Orchestrator runs the five specialist agents sequentially and stops at the first failure:

- **Analyst, Architect, Developer, Technical Writer:** if any of the first four agents fails (provider error, empty response, or any exception), the Orchestrator immediately stops the pipeline without calling subsequent agents and returns `WorkflowRun(status="failed")`. No partial or fabricated results are passed downstream.
- **QAAgent:** any provider failure or JSON-verdict validation error transitions the QA step to `status="failed"` with verdict `NEEDS_WORK`. The final `WorkflowRun.status` becomes `"completed"` only when `quality.status == "completed"` **and** `verdict == "PASS"`. Otherwise the run is `"failed"`.

Raw exception text is never stored in `qa_report` or surfaced in API responses; only the exception type name is included in a safe description (e.g. `QA validation failure (ConnectionError): QA output could not be validated; workflow rejected.`).

## Component boundaries

- **API layer:** validates requests and returns typed responses.
- **Orchestrator:** owns execution order and passes artifacts between agents.
- **Agent classes:** implement specialist behavior using the configured provider or deterministic fallback.
- **Provider adapter:** isolates the chat-completions HTTP contract from agent logic.
- **Prompt registry:** defines one role-specific system instruction per agent.
- **Evaluation harness:** runs an external, versioned benchmark against a local model and records screening results.
- **Documentation checks:** validate Markdown metadata, links, anchors, and generated index data in CI.
- **Claim verifier boundary:** independently checks claims against pinned source evidence; adapter integration is planned.
- **Contracts:** define validated request, result, and workflow response models.

## Safety boundaries

1. Agent output is untrusted input.
2. Generated code is stored as text and is never executed by the orchestration service.
3. External actions require explicit permissions and, where appropriate, human approval.
4. Secrets are supplied through environment variables and never committed.
5. Provider failures are surfaced; they do not silently fall back to fabricated AI output.
6. QA's PASS verdict applies to the submitted artifacts, not to an unexecuted software implementation.
7. Evaluation reports may contain model output; do not include confidential prompts or sensitive data in the suite.
8. No LLM-generated status can override deterministic verification rules or publication gates.

## Current limitations

- Workflow execution is synchronous and in-memory.
- No shared persistent memory or workflow history exists yet.
- Agent handoffs use typed artifacts; there is no conversational message bus.
- No automatic QA repair loop exists yet.
- No monitoring frontend exists yet.
- The developer agent proposes changes but does not modify repository files.
- The evaluation harness has only three initial scenarios and uses lexical checks plus mandatory human review.
- The claim-verifier adapter and unified publication gate are documented but not implemented.

## Next steps

1. Persist workflow runs, agent messages, and artifacts.
2. Add explicit message contracts and clarification requests.
3. Expand evaluation cases and add pairwise/model-version comparison.
4. Add a bounded QA → Developer correction loop.
5. Implement and test the versioned AI Claim Verification adapter.
6. Add a deterministic verification orchestrator with explicit hold/release rules.
7. Build a web dashboard for workflow state, agent outputs, evidence, and verification findings.
