#!/usr/bin/env python3
"""Validate docs/ YAML Frontmatter and build a deterministic JSON index.

The accepted Frontmatter is intentionally a small YAML subset so this tool
uses only the Python standard library and behaves identically in local runs
and GitHub Actions.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
OUTPUT = DOCS_DIR / "generated" / "docs-index.json"
REQUIRED_FIELDS = {"title", "description", "doc_type", "status", "updated", "tags"}
SCALAR_FIELDS = {"title", "description", "doc_type", "status", "updated"}
ALLOWED_DOC_TYPES = {"architecture", "guide", "reference", "roadmap", "standard", "verification"}
ALLOWED_STATUSES = {"current", "draft", "planned", "archived"}
KEY_RE = re.compile(r"^([a-z_]+):\s*(.*?)\s*$")


class FrontmatterError(ValueError):
    """Raised when a document does not follow the required metadata contract."""


def parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("missing YAML Frontmatter opening delimiter")

    try:
        closing = lines.index("---", 1)
    except ValueError as exc:
        raise FrontmatterError("missing YAML Frontmatter closing delimiter") from exc

    data: dict[str, Any] = {}
    for number, line in enumerate(lines[1:closing], start=2):
        if not line.strip():
            continue
        match = KEY_RE.fullmatch(line)
        if not match:
            raise FrontmatterError(f"unsupported Frontmatter syntax at line {number}")
        key, raw_value = match.groups()
        if key in data:
            raise FrontmatterError(f"duplicate metadata key: {key}")
        if key not in REQUIRED_FIELDS:
            raise FrontmatterError(f"unknown metadata key: {key}")

        if key == "tags":
            if not (raw_value.startswith("[") and raw_value.endswith("]")):
                raise FrontmatterError("tags must use inline YAML list syntax: [tag-a, tag-b]")
            values = [item.strip().strip("'").strip('"') for item in raw_value[1:-1].split(",")]
            data[key] = [item for item in values if item]
        else:
            value = raw_value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            data[key] = value

    missing = REQUIRED_FIELDS - data.keys()
    if missing:
        raise FrontmatterError("missing required field(s): " + ", ".join(sorted(missing)))

    for key in SCALAR_FIELDS:
        if not isinstance(data[key], str) or not data[key].strip():
            raise FrontmatterError(f"{key} must be a non-empty scalar")

    if data["doc_type"] not in ALLOWED_DOC_TYPES:
        raise FrontmatterError("doc_type must be one of: " + ", ".join(sorted(ALLOWED_DOC_TYPES)))
    if data["status"] not in ALLOWED_STATUSES:
        raise FrontmatterError("status must be one of: " + ", ".join(sorted(ALLOWED_STATUSES)))

    try:
        date.fromisoformat(data["updated"])
    except ValueError as exc:
        raise FrontmatterError("updated must use YYYY-MM-DD format") from exc

    if not isinstance(data["tags"], list) or not data["tags"]:
        raise FrontmatterError("tags must contain at least one value")
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9-]*", tag) for tag in data["tags"]):
        raise FrontmatterError("tags may contain lowercase letters, digits, and hyphens only")

    return data


def build_index() -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for path in sorted(DOCS_DIR.rglob("*.md")):
        if "generated" in path.relative_to(DOCS_DIR).parts:
            continue
        metadata = parse_frontmatter(path)
        documents.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "title": metadata["title"],
                "description": metadata["description"],
                "doc_type": metadata["doc_type"],
                "status": metadata["status"],
                "updated": metadata["updated"],
                "tags": metadata["tags"],
            }
        )
    return documents


def render(documents: list[dict[str, Any]]) -> str:
    return json.dumps(
        {"schema_version": 1, "documents": documents},
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if the committed JSON index is missing or out of date",
    )
    args = parser.parse_args()

    try:
        expected = render(build_index())
    except (OSError, FrontmatterError) as error:
        print(f"Documentation index error: {error}", file=sys.stderr)
        return 1

    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != expected:
            print(f"{OUTPUT.relative_to(ROOT)} is missing or out of date; run: python scripts/build_docs_index.py")
            return 1
        print(f"Documentation index is up to date ({len(json.loads(expected)['documents'])} documents).")
        return 0

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(expected, encoding="utf-8")
    print(f"Generated {OUTPUT.relative_to(ROOT)} ({len(json.loads(expected)['documents'])} documents).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
