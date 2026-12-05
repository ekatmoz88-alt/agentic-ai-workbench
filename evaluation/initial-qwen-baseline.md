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
