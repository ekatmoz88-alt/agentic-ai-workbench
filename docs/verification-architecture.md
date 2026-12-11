---
title: "Unified AI Verification"
description: "How workflow QA, documentation checks, evidence-based claim verification, and model evaluation fit together."
doc_type: verification
status: current
updated: 2026-12-11
tags: [ai, verification, evidence, documentation]
---

# Unified AI Verification

## Purpose

The workbench should not ask one AI agent to judge whether its own answer is correct. It coordinates the workflow and runs independent checks against the resulting artifacts.

## Four complementary check groups

| Check group | What it checks | What it cannot prove |
|---|---|---|
| Workflow QA | Requirements, handoffs, consistency between agent outputs | That unexecuted code works |
| Documentation QA | Frontmatter, Markdown structure, links, anchors, generated index | That every technical statement is true |
| Claim verification | AI claims against pinned source code, tests, configuration, logs, and CI evidence | Facts for which no evidence is available |
| Model evaluation | Repeatable model behavior across a test suite | Correctness of one particular generated artifact |

## Verification flow

```mermaid
flowchart TD
    A[Agent produces artifact] --> B[Record artifact and source revision]
    B --> C[Workflow QA]
    B --> D[Documentation QA when artifact is Markdown]
    B --> E[Claim verification when artifact contains factual claims]
    C --> F[Deterministic verification orchestrator]
    D --> F
    E --> F
    F --> G{Required checks pass?}
    G -->|Yes| H[Verified for the checked scope]
    G -->|No or evidence missing| I[Held with findings]
    I --> J[Correction or human review]
```

Model evaluation runs separately. Its score can inform model selection and prompt changes, but it does not replace checks on an individual artifact.

## Claim verification contract

The intended verifier request must identify:

- the claim being checked;
- repository identity and immutable commit SHA;
- evidence references with file path and exact location;
- the expected verification method;
- the artifact or workflow run to which the result belongs.

The response must separate the model's suggestion from the verifier's result. The LLM may return `proposed_status`; only deterministic orchestration may set final `status` and `publication_allowed`.

Repository evidence should be pinned. For source anchors, retain the commit SHA, blob SHA, line range, and line hash where the verifier supports them. If an anchor no longer matches, the evidence must be revalidated rather than silently trusted.

## Decision rules

- `supported`: direct evidence supports the claim at the pinned revision.
- `contradicted`: direct evidence conflicts with the claim.
- `insufficient_evidence`: available material does not justify either conclusion.
- `not_checked`: the check has not run.

Missing evidence is not the same as proof that a claim is false.

A blocking policy finding must keep publication disabled. The model's `proposed_status` must never be copied into the final status. The verifier and orchestrator own this decision through deterministic rules.

## Integration status

- Markdown metadata validation, Markdown linting, link checking, and documentation index generation are introduced by this change.
- The workbench's current five-agent workflow and local AI Evaluation Lab remain in place.
- AI Claim Verification remains a separately versioned companion repository. Its current main-branch CI run #5 passed the K1-K9/I1-I8 test step and the known-good publication-gate fixture at commit `09766fd2508ae850de24ee4cac4f827e605d664e`. The Workbench adapter, shared result contract, and end-to-end integration are still not implemented.
- The executable adapter, shared result schema, and end-to-end publication gate are planned; this document does not claim they already exist.

## Non-goals

- Treating an LLM's confidence or self-assessment as evidence.
- Treating a green model-evaluation score as proof that a particular answer is correct.
- Treating README text as proof of implemented behavior.
- Automatically publishing an artifact when evidence is missing.
