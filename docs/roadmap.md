---
title: "Roadmap"
description: "Implementation stages for the agent workbench and its unified AI verification layer."
doc_type: roadmap
status: current
updated: 2026-12-11
tags: [roadmap, quality, verification]
---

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

## Stage 4 — Documentation quality gates

- [x] Define required YAML Frontmatter for Markdown files in `docs/`.
- [x] Add CI checks for Markdown structure and broken links/anchors.
- [x] Generate a JSON documentation index from the files and their metadata.
- [ ] Extend the metadata contract to other Markdown locations when needed.

## Stage 5 — Evidence-based claim verification

- [x] Run the ACV-METHOD 2.0 K1-K9/I1-I8 regression suite and known-good publication-gate fixture successfully in the companion repository (CI run #5; commit `09766fd2508ae850de24ee4cac4f827e605d664e`).
- [ ] Define and version the Workbench ↔ AI Claim Verification adapter contract.
- [ ] Verify claims against pinned commits, blob hashes, line ranges, and test/CI evidence.
- [ ] Make deterministic orchestration own final status and publication permission.
- [ ] Add negative tests proving that blocking findings cannot be overridden by an LLM.
- [ ] Keep insufficient evidence distinct from a contradicted claim.

## Stage 6 — Unified workflow verification

- [ ] Run document checks and claim verification on selected workflow artifacts.
- [ ] Attach findings and evidence references to each artifact.
- [ ] Hold outputs when required checks fail or evidence is insufficient.
- [ ] Add a bounded correction cycle and require human review after its retry limit.
- [ ] Add an audit report with commit identity, check versions, results, and timestamps.

## Stage 7 — Shared memory and agent communication

- [ ] Add persistent workflow runs, agent messages, and artifacts.
- [ ] Add explicit agent-to-agent messages and clarification requests.

## Stage 8 — Web application

- [ ] Add task submission and workflow history.
- [ ] Visualize agent stages, artifacts, evidence, and QA findings.
- [ ] Add evaluation run history and model comparison.
- [ ] Add approval and retry controls.

## Safety and scope boundaries

- The Developer agent currently creates an implementation plan; it does not edit or execute generated code.
- Evaluation screening scores are not certification; human review is required.
- LLM output is untrusted and must not be executed automatically.
- Remote model APIs may incur charges. Local Ollama is the no-paid-API-key development path.
- Only deterministic verification rules may set final verification status and publication permission.
