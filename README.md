# Agentic AI Workbench

A modular platform for coordinating specialized AI agents and independently checking their outputs.

## Unified AI verification

The workbench brings several kinds of checks into one workflow:

1. **Agent workflow QA** — checks requirements, handoffs, plans, and generated documentation.
2. **Documentation QA** — validates Markdown structure and metadata, checks links and anchors, and builds a machine-readable documentation index.
3. **Evidence-based claim verification** — checks factual AI claims against pinned repository evidence. The companion [AI Claim Verification](https://github.com/ekatmoz88-alt/ai-claim-verification) project defines this verifier boundary.
4. **AI Evaluation Lab** — evaluates model behavior across repeatable test cases. Evaluation scores are screening signals, not proof that a particular answer is correct.

The final verification status and permission to publish must be set by deterministic rules. An LLM can suggest a status, but cannot approve its own output.

**Integration status:** documentation quality gates are implemented in this branch. The ACV-METHOD 2.0 companion repository currently has a successful CI run for its K1-K9/I1-I8 tests and known-good publication-gate fixture. The Workbench adapter and unified publication gate remain planned.

See [Unified verification architecture](docs/verification-architecture.md), [Architecture](docs/architecture.md), and [Roadmap](docs/roadmap.md).

## Current implementation

The FastAPI backend runs five specialist agents in sequence: Analyst, Architect, Developer, Technical Writer, and QA. Each agent has its own system instruction and receives the relevant outputs from earlier agents.

The application supports three modes:

- **Deterministic demo:** no model calls and no API key required.
- **Local Ollama:** run an open model on your own computer through the OpenAI-compatible local API. No paid API key is required.
- **Remote LLM API:** configure a provider key, base URL, and model. Remote usage may cost money.

## AI Evaluation Lab

The repository includes a repeatable, local evaluation suite for checking model behavior on technical-documentation tasks. It tests evidence vs. observation, API-contract contradictions, and self-correction.

See [AI Evaluation Lab](evaluation/README.md) for the rubric, test cases, runner, and initial Qwen 2.5 1.5B manual baseline.

Run the suite against a local Ollama model from the repository root:

```bash
ollama serve
# In another terminal:
python3 evaluation/run_local.py --model qwen2.5:1.5b
```

The runner saves a JSON report locally under `evaluation/results/`. Its regex score is only an initial screen; a human must review the meaning of every response. Automated scoring is not treated as proof of model quality.

## Documentation checks

Markdown files under `docs/` use required YAML Frontmatter. The documentation workflow checks metadata, Markdown style, links, and anchors, then verifies that the generated JSON index is up to date.

Regenerate the index after adding or editing a document:

```bash
python3 scripts/build_docs_index.py
```

Check whether the committed index matches the current documents:

```bash
python3 scripts/build_docs_index.py --check
```

The generated file is `docs/generated/docs-index.json`; it can be consumed by a future frontend without maintaining a separate card array by hand.

## Run the backend locally

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

Open the API explorer at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Enable local Ollama for the backend (optional)

Install Ollama and download a model. Then set these values in `backend/.env`:

```env
LLM_API_KEY=
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:1.5b
LLM_TIMEOUT_SECONDS=120
```

The local adapter uses a placeholder token accepted by Ollama's OpenAI-compatible endpoint; no paid API key is sent. Model speed depends on computer hardware. For Linux installation, see [Ollama installation instructions](https://ollama.com/download/linux).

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


## Public portfolio deployment

The repository includes a Render Blueprint at `render.yaml` for deploying the FastAPI backend as a public web service.

1. In Render, create a new Blueprint and connect this repository.
2. Select branch `feat/interactive-integration-workflow` while the portfolio pull request is under review.
3. Render reads `render.yaml` and creates the API service. The free instance may sleep after 15 minutes without traffic.
4. Copy the service URL (for example, `https://your-service.onrender.com`).
5. Open the portfolio site, go to Workflow Demo, paste the backend URL into the API connection field, and check the connection.

The public demo uses the deterministic agent provider by default. No LLM key is required. Do not add a private API key to frontend code. Remote model mode requires a server-side secret and can incur provider charges.

The API is public and the sample workflow is synchronous. Do not submit confidential or personal data. CORS is not authentication; add rate limiting and abuse protection before promoting this endpoint as a production service.
