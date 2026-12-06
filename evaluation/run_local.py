#!/usr/bin/env python3
"""Run the reproducible AI evaluation suite against a local Ollama model.

Only Python's standard library is used. Automated checks are lexical gates,
not a substitute for a human semantic review.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SUITE_PATH = Path(__file__).with_name("suite.json")
RESULTS_DIR = Path(__file__).with_name("results")
DEFAULT_HOST = "http://127.0.0.1:11434"


def load_suite() -> dict[str, Any]:
    with SUITE_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def score_answer(case: dict[str, Any], answer: str) -> dict[str, Any]:
    """Apply transparent regex screening rules to one model answer."""
    checks: list[dict[str, Any]] = []
    earned = 0
    maximum = 0

    for check in case["checks"]:
        weight = int(check["weight"])
        mode = check["mode"]
        maximum += weight

        if mode not in ("match", "not_match"):
            raise ValueError(f"Unsupported check mode: {mode}")

        matched = (
            re.search(
                check["pattern"],
                answer,
                flags=re.IGNORECASE,
            )
            is not None
        )

        if mode == "match":
            passed = matched
        else:
            passed = not matched

        if passed:
            earned += weight

        checks.append(
            {
                "id": check["id"],
                "name": check["name"],
                "weight": weight,
                "passed": passed,
                "matched": matched,
            }
        )

    percent = round((earned / maximum) * 100, 1) if maximum else 0.0

    return {
        "case_id": case["id"],
        "title": case["title"],
        "score": earned,
        "max_score": maximum,
        "percent": percent,
        "screening_status": "PASS" if percent >= 60 else "NEEDS_REVIEW",
        "checks": checks,
        "answer": answer,
        "human_review_required": True,
    }


def ask_ollama(
    *,
    host: str,
    model: str,
    prompt: str,
    timeout: int,
) -> str:
    url = host.rstrip("/") + "/api/chat"

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"temperature": 0, "seed": 42},
        "keep_alive": "5m",
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Cannot reach Ollama at {url}. "
            f"Start it with 'ollama serve'. Details: {error}"
        ) from error

    message = result.get("message", {})
    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(
            f"Ollama returned no text for model '{model}'."
        )

    return content.strip()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate a local Ollama model on API documentation QA tasks."
    )

    parser.add_argument(
        "--model",
        default="qwen2.5:1.5b",
        help="Ollama model tag",
    )
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="Ollama server URL",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=240,
        help="Request timeout in seconds",
    )
    parser.add_argument(
        "--case",
        action="append",
        help="Run only this case ID; may be repeated",
    )

    args = parser.parse_args()

    suite = load_suite()
    cases = suite["cases"]

    if args.case:
        requested = set(args.case)
        known_ids = {case["id"] for case in cases}
        unknown = requested - known_ids

        if unknown:
            parser.error(
                "Unknown case ID(s): " + ", ".join(sorted(unknown))
            )

        cases = [
            case for case in cases
            if case["id"] in requested
        ]

    report: dict[str, Any] = {
        "suite_id": suite["suite_id"],
        "suite_version": suite["version"],
        "model": args.model,
        "ollama_host": args.host,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "scoring_note": suite["scoring_note"],
        "human_review_required": True,
        "results": [],
    }

    print(f"Model: {args.model}")
    print(f"Evaluation cases: {len(cases)}")
    print(
        "Automated score is only a first-pass screen; "
        "review every answer manually.\n"
    )

    try:
        for index, case in enumerate(cases, start=1):
            print(
                f"[{index}/{len(cases)}] {case['title']} ...",
                flush=True,
            )

            answer = ask_ollama(
                host=args.host,
                model=args.model,
                prompt=case["prompt"],
                timeout=args.timeout,
            )

            result = score_answer(case, answer)
            report["results"].append(result)

            print(
                f"  Screening score: {result['score']}/"
                f"{result['max_score']} "
                f"({result['percent']}%) — "
                f"{result['screening_status']}"
            )

            for check in result["checks"]:
                mark = "PASS" if check["passed"] else "CHECK"
                print(f"    [{mark}] {check['name']}")

            print("\n--- MODEL ANSWER ---")
            print(answer)
            print("--- END ANSWER ---\n")

    except (RuntimeError, TimeoutError) as error:
        print(f"Evaluation stopped: {error}", file=sys.stderr)
        return 2

    total_score = sum(
        item["score"] for item in report["results"]
    )
    total_max = sum(
        item["max_score"] for item in report["results"]
    )

    report["total_score"] = total_score
    report["total_max_score"] = total_max
    report["total_percent"] = (
        round(total_score / total_max * 100, 1)
        if total_max
        else 0
    )
    report["finished_at"] = datetime.now(timezone.utc).isoformat()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )
    report_path = RESULTS_DIR / (
        f"{timestamp}_{args.model.replace(':', '-')}.json"
    )

    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"TOTAL SCREENING SCORE: "
        f"{total_score}/{total_max} "
        f"({report['total_percent']}%)"
    )
    print(f"Report saved to: {report_path.relative_to(ROOT)}")
    print(
        "HUMAN REVIEW REQUIRED: "
        "regex matches do not prove semantic correctness."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
