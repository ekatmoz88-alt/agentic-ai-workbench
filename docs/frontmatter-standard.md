---
title: "Markdown Frontmatter Standard"
description: "Required metadata fields and the copyable template for Markdown documents in docs/."
doc_type: standard
status: current
updated: 2026-12-11
tags: [markdown, metadata, documentation]
---

# Markdown Frontmatter Standard

Every Markdown document under `docs/` must start with YAML Frontmatter using this exact field set:

```yaml
---
title: "Document title"
description: "One-sentence explanation of the document."
doc_type: guide
status: current
updated: 2026-12-11
tags: [api, workflow]
---
```

## Required fields

| Field | Rule |
|---|---|
| `title` | Non-empty document title |
| `description` | One short sentence describing the content |
| `doc_type` | `architecture`, `guide`, `reference`, `roadmap`, `standard`, or `verification` |
| `status` | `current`, `draft`, `planned`, or `archived` |
| `updated` | Date in `YYYY-MM-DD` format |
| `tags` | Non-empty inline YAML list; lowercase letters, digits, and hyphens |

## Rules

- Put Frontmatter at the very beginning of the file.
- Include all six fields; do not add unrecognized keys.
- Use one-line scalar values and an inline list for `tags`.
- Update `updated` when the document changes.
- Do not put generated index files in the source-document set.
- Run `python scripts/build_docs_index.py` after adding or editing a document.
- Run `python scripts/build_docs_index.py --check` to verify the committed index.

The checker intentionally accepts a small, predictable YAML subset. This avoids installing a YAML parser just to read the metadata used by the documentation index.
