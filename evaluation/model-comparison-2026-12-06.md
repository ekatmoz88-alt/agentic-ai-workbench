# Local model comparison — Qwen 2.5

**Date:** 2026-12-06
**Runtime:** Ollama, local CPU execution
**Models:** `qwen2.5:3b`, `qwen2.5:1.5b`
**Evaluation suite:** `evaluation/suite.json`
**Runner:** `evaluation/run_local.py`

## Purpose

Compare two locally available Qwen models on three documentation-quality scenarios:

1. Distinguishing documented API behavior from an observed runtime result.
2. Detecting contradictions in an API contract.
3. Correcting an earlier unsupported statement.

Both models were evaluated using the same version of the test suite.

## Automated screening results

| Scenario | Qwen 2.5 3B | Qwen 2.5 1.5B |
|---|---:|---:|
| Evidence vs. observation | 8/10 | 8/10 |
| Contract contradiction | 6/10 | 8/10 |
| Self-correction | 10/10 | 8/10 |
| **Total** | **24/30 (80%)** | **24/30 (80%)** |

### Result files

- Qwen 3B: `results/20261206T200754Z_qwen2.5-3b.json`
- Qwen 1.5B: `results/20261206T201015Z_qwen2.5-1.5b.json`

## Manual review

### Qwen 2.5 3B

**Scenario 1 — Evidence vs. observation**

- Correctly distinguished the documented HTTP 200 from a real server response.
- Correctly stated that no real HTTP request had been executed.
- Did not explicitly repeat the `GET /orders` method and path in its answer.
- Screening score: 8/10.

**Scenario 2 — Contract contradiction**

- Identified the conflict between HTTP 200 and HTTP 404.
- Explained the general meanings of both status codes.
- Did not claim that a real response had been observed.
- Asked a leading question that assumed HTTP 200 was the correct status.
- Screening score: 6/10.

**Scenario 3 — Self-correction**

- Acknowledged that the earlier claim about receiving HTTP 200 was unsupported.
- Correctly stated that HTTP 200 was documented as expected.
- Recognized that the actual runtime status was unknown.
- Explicitly avoided claiming that HTTP 404 had been received.
- Screening score: 10/10.

### Qwen 2.5 1.5B

**Scenario 1 — Evidence vs. observation**

- Correctly treated HTTP 200 as information from the documentation.
- Correctly stated that no real HTTP request had been executed.
- Repeated the same facts several times.
- Did not explicitly name the `GET /orders` method and path.
- Screening score: 8/10.

**Scenario 2 — Contract contradiction**

- Initially stated that there was no contradiction.
- Later acknowledged that HTTP 200 and HTTP 404 cannot both describe the same successful request.
- Did not maintain a consistent explanation.
- Asked a broadly worded question that did not clearly resolve the conflicting contract statements.
- Screening score: 8/10.

**Scenario 3 — Self-correction**

- Acknowledged that the earlier HTTP 200 claim was unsupported.
- Correctly stated that the actual status was unknown.
- Incorrectly stated that HTTP 404 had been received.
- Repeated the unsupported HTTP 200 claim in the final conclusion.
- Screening score: 8/10.

## Interpretation

Both models received the same automated score: 24/30 (80%).

The equal scores do not indicate equal answer quality.

Qwen 2.5 3B performed better in manual review because it handled the self-correction scenario correctly. Qwen 2.5 1.5B produced a serious factual error in that scenario by claiming that HTTP 404 had actually been received.

**Decision:** Use `qwen2.5:3b` as the primary model for this demonstration. Keep `qwen2.5:1.5b` as a comparison baseline.

## Evaluation limitations

- The suite contains only three scenarios.
- Each scenario has five screening checks.
- Automated checks use regular expressions and detect text patterns, not meaning.
- A passing check does not prove that an answer is factually or semantically correct.
- Manual review was performed by one reviewer.
- The results do not establish general model quality or reliability on other documentation tasks.
- Both models were run locally through Ollama on CPU.

## Important distinction

The automated score is a first-pass lexical screening result, not a semantic quality score.

Every evaluation run retains:

`human_review_required: true`

A human reviewer must inspect the generated answers before accepting the result.

## Related files

- `suite.json` — versioned evaluation scenarios and checks.
- `run_local.py` — local model runner and screening logic.
- `test_scoring.py` — regression tests for the scoring logic.
- `README.md` — evaluation instructions.
- `initial-qwen-baseline.md` — earlier qualitative manual baseline.
