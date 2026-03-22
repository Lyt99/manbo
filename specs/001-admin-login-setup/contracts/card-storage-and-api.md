# Contract: Card Storage Refactor & API Compatibility

**Feature**: 001-admin-login-setup
**Date**: 2026-03-17

## Scope

Defines compatibility expectations while moving comments/links storage into card Markdown files.

---

## API Compatibility Matrix

| Endpoint | Contract status | Notes |
|---|---|---|
| `GET /api/cards` | Unchanged | Keep `data` envelope and enriched fields |
| `GET /api/cards/random` | Unchanged | Same output shape as card list items |
| `GET /api/cards/{card_id}` | Unchanged | Keep nested `links[]` and `comments[]` |
| `POST /api/cards` | Unchanged | Same request/response semantics |
| `PUT /api/cards/{card_id}` | Unchanged | Same partial update behavior |
| `DELETE /api/cards/{card_id}` | Unchanged | Keep `204` no-content |
| `GET /api/links` | Unchanged | Keep global query semantics and `creator_display_name` |
| `POST /api/links` | Unchanged | Same validation/status behavior |
| `DELETE /api/links/{link_id}` | Unchanged | Keep `204` no-content |
| `POST /api/cards/{card_id}/comments` | Unchanged | Keep `author_display_name` in response |
| `DELETE /api/cards/{card_id}/comments/{comment_id}` | Unchanged | Keep `204` no-content |

---

## Error Contract

Keep structured error detail format unchanged:

```json
{
  "detail": {
    "code": "...",
    "message": "..."
  }
}
```

Preserve status code behavior for current 4xx flows (403/404/409/422).

---

## Internal Storage Contract (new)

- Authoritative source: `data/cards/<id>.md`
- Front matter keys required: `id`, `title`, `owner_id`, `created_at`, `updated_at`, `links`, `comments`
- Markdown body maps to API field `body`
- Atomic write required for every persistence operation

### Comment format in Markdown

Each comment is stored as three lines within `## Comments`:

```
<!-- comment id="<uuid>" card_id="<uuid>" author_id="<uuid>" author_name="<display name>" created_at="<ISO8601>" -->
**<display name>** · YYYY-MM-DD HH:MM
comment body text
```

- Metadata (including `author_name`) is in the HTML comment — not rendered by Markdown viewers.
- The second line is a human-readable author header rendered visibly in Markdown.
- Body text starts from the third line; the author header line is skipped during parsing.
- Multiple comments separated by blank lines. Empty state uses `- (none)`.

### Link format in Markdown

Each link is stored as two lines within `## Links`:

```
<!-- link id="<uuid>" card_a_id="<uuid>" card_b_id="<uuid>" creator_id="<uuid>" created_at="<ISO8601>" -->
outbound → <target_card_id>
```

Direction is either `outbound` or `inbound`. Multiple links separated by blank lines. Empty state uses `- (none)`.

---

## Non-Goals

- No API redesign to expose raw markdown/front-matter structure.
- No frontend protocol changes required for this refactor.
