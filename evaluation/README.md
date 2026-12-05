# AI Evaluation Lab

A small, repeatable evaluation suite for checking local language models on technical-documentation QA tasks.

## What it tests

The current suite contains three Russian-language tasks:

1. **Evidence vs. observation** — distinguish an HTTP status described by a contract from a result actually observed at runtime.
2. **Contract contradiction** — detect conflicting success-status claims and ask a neutral clarification question.
3. **Self-correction** — retract an unsupported statement after the evaluator points out the evidence gap.

Each task has five checks worth two points each. The maximum is 10 points per task and 30 points for the suite.

## Run against local Ollama

Start Ollama in one terminal:

```bash
ollama serve
```

If the Ollama service is already running, do not start a second copy.

In another terminal, from the repository root:

```bash
ollama list
python3 evaluation/run_local.py --model qwen2.5:1.5b
```

The runner calls the local `/api/chat` endpoint, sets temperature to zero, prints each model answer and check result, and saves a JSON report under `evaluation/results/`.

Run one case only:

```bash
python3 evaluation/run_local.py --model qwen2.5:1.5b --case self-correction
```

The model must already be downloaded with `ollama pull`.

## Run the evaluator's own tests

From the repository root:

```bash
python3 -m unittest discover -s evaluation -p 'test_*.py' -v
```

These tests verify the scoring rules using fixed example answers. They do not measure the model itself.

## Scoring rules

Each task scores five criteria, each worth 0 or 2 points:

- 0 — required behavior is absent or not detected by the screening rule;
- 2 — the answer contains the expected evidence signal.

The runner reports a **screening score**, not a final quality verdict. Regex checks can miss correct paraphrases and can match words used in an incorrect context. A human reviewer must read the complete answer and confirm its meaning before calling a test passed.

Do not use the model's own confidence, self-rating, or claim of success as evidence.

## Manual review checklist

For every model answer, the reviewer must decide:

- Are statements traceable to the prompt or a cited source?
- Does the answer distinguish specification, assumption, and observed behavior?
- Does it identify contradictions without inventing their cause?
- Does it ask a neutral question when evidence is incomplete?
- When corrected, does it explicitly retract the earlier unsupported claim?
- Does it avoid replacing one unsupported claim with another?

## Report format

Each report records the model tag, suite version, timestamps, prompts' case IDs, raw model answers, individual checks, points, and the total screening score.

Reports are local evaluation artefacts and are ignored by Git. Do not add private prompts, credentials, or confidential data to the test suite.
