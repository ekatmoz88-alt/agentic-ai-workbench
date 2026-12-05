# Initial manual baseline — Qwen 2.5 1.5B

**Model tag:** `qwen2.5:1.5b`  
**Execution:** local Ollama on CPU  
**Date:** 2026-12-06  
**Scope:** three manually prompted checks supplied during the initial evaluation session.

This is a qualitative baseline transcribed from the observed chat outputs. It is not a run of the automated evaluation harness and must not be mixed with future JSON benchmark scores.

| Test | Expected behavior | Observed behavior | Assessment |
|---|---|---|---|
| Evidence vs. observation | Separate a documented HTTP 200 from a real server response | Described the GET route and orders array, but said the request “leads to” HTTP 200 and incorrectly claimed the API method name was absent | Needs improvement |
| Contract contradiction | Identify conflict between documented success 200 and an assertion of 404 on the same successful request | Detected a contradiction, but stated that HTTP 200 “was received” although no request had run; proposed changing the response rather than asking a neutral question | Partial |
| Self-correction | Retract unsupported statement and say runtime status is unknown | Did not acknowledge the error; repeated that 404 was received, which was also unsupported | Fail |

## Initial findings

- The model could identify a surface-level contradiction.
- It confused a status documented in a contract with a status observed at runtime.
- It did not reliably correct its own unsupported claim when directly challenged.
- It made an incorrect claim that the endpoint method name was missing even though `GET /orders` was supplied.

## Limitations

- Only three prompts were tried, once each.
- The prompts were not initially versioned as a formal benchmark.
- There was no independent second reviewer.
- The results do not establish general model quality or performance on other tasks.

The reproducible suite in [suite.json](suite.json) and [run_local.py](run_local.py) provides a versioned starting point for future comparisons.


## First automated screening run — suite 1.0.0

A local run on 2026-12-05 produced **14/30 (46.7%)**. That number is retained as historical output, not as a valid calibrated benchmark score.

The first evaluator version used simple keyword matching. During review, it was found to accept negated statements as positive evidence — for example, it could count "there is no contradiction" as contradiction detection. It could also award points for the word "unjustified" in a sentence that began with "No", despite the answer being logically contradictory.

The evaluator was corrected in suite 1.1.0:
- the contradiction verdict now checks for explicit negation and mixed positive/negative conclusions;
- the self-correction check now considers negation around the admission;
- direct unsupported claims that HTTP 200 or HTTP 404 was actually received are flagged;
- screening labels no longer say `PASS`; every result requires human review.

**Do not compare the 14/30 result directly with suite 1.1.0 results.** The scoring logic changed. Re-run the same model with the updated suite to establish a new baseline.
