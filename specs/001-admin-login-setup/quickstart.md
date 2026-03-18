# Quickstart — Card Markdown Embedded Relations

## Goal

Refactor persistence so card links/comments are stored inside each card Markdown file instead of standalone JSON relation files.

## Prerequisites

- Python 3.12+
- uv
- Existing backend test setup

## 1. Baseline validation

```bash
cd backend
uv run pytest -v
```

## 2. Storage migration preparation

Confirm legacy storage currently exists (before migration):

- `data/cards/*.json`
- `data/links/links.json`
- `data/comments/*.json`

## 3. Run migration path (implementation phase)

After implementation, run migration command/script to generate:

- `data/cards/*.md` with YAML front matter + markdown body

Keep old JSON files as backup until verification passes.

## 4. Verify API compatibility

Run backend tests focused on cards/links/comments:

```bash
cd backend
uv run pytest tests/test_cards.py tests/test_links.py tests/test_comments.py -v
```

## 5. Spot-check responses

Key compatibility checks:

- `GET /api/cards` still returns `data[]` with `owner_display_name` and `link_count`
- `GET /api/cards/{id}` still includes nested `links` and `comments`
- `GET /api/links` and link create/delete semantics unchanged
- comment add/delete semantics unchanged

## 6. Cleanup stage (after confidence)

- Stop writing to legacy `links.json` and `comments/*.json`
- Archive/remove legacy relation files only after successful verification window

## Notes

- Storage changes are internal; API contract should remain stable.
- Use deterministic front matter ordering and atomic file writes.
