# Data Model: Card Markdown Embedded Relations

**Feature**: 001-admin-login-setup
**Date**: 2026-03-17

---

## Storage Overview

Card becomes the primary persistence unit in Markdown:

- `data/cards/<card_id>.md` (**authoritative**)
- `data/links/links.json` (legacy, to be retired)
- `data/comments/<card_id>.json` (legacy, to be retired)

Each card file contains:
1. YAML front matter for structured metadata
2. Markdown body for card content

---

## Entity: CardDocument (embedded model)

Represents one persisted card file.

### Front Matter Fields

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `id` | string | UUID v4, unique, immutable | Card identifier |
| `title` | string | non-empty | Card title |
| `owner_id` | string | existing user id | Card owner |
| `created_at` | string | ISO-8601 UTC | immutable |
| `updated_at` | string | ISO-8601 UTC | updates on card edits and relation/comment edits |
| `links` | array[EmbeddedLink] | default `[]` | card-related links metadata |
| `comments` | array[EmbeddedComment] | default `[]` | card comments metadata |

### Markdown Body

- Stored after front matter separator.
- Maps to API field `body`.

---

## Entity: EmbeddedLink

Stored in `CardDocument.links`.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `id` | string | UUID v4 | Link id |
| `card_a_id` | string | existing card id | canonical min id |
| `card_b_id` | string | existing card id | canonical max id |
| `creator_id` | string | existing user id | user who created link |
| `created_at` | string | ISO-8601 UTC | immutable |

### Validation Rules

- `card_a_id != card_b_id`.
- Link pair must be unique across whole graph.
- Canonical ordering enforced: `(card_a_id, card_b_id) = sorted(pair)`.

---

## Entity: EmbeddedComment

Stored in `CardDocument.comments`.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `id` | string | UUID v4 | Comment id |
| `card_id` | string | must equal parent card `id` | denormalized safety field |
| `author_id` | string | existing user id | comment author |
| `body` | string | non-empty after trim | immutable content |
| `created_at` | string | ISO-8601 UTC | immutable |

### Validation Rules

- Empty/whitespace-only comment body rejected.
- Comments are append/delete only; no edit operation.

---

## File Shape Example

```md
---
id: "2f1f..."
title: "Example card"
owner_id: "9b3a..."
created_at: "2026-03-17T08:00:00+00:00"
updated_at: "2026-03-17T08:30:00+00:00"
links:
  - id: "8c9d..."
    card_a_id: "2f1f..."
    card_b_id: "d41e..."
    creator_id: "9b3a..."
    created_at: "2026-03-17T08:15:00+00:00"
comments:
  - id: "aa11..."
    card_id: "2f1f..."
    author_id: "9b3a..."
    body: "需要后续补充案例"
    created_at: "2026-03-17T08:20:00+00:00"
---

Markdown body content here...
```

---

## Relationships

- User (1) -> (N) CardDocument via `owner_id`
- User (1) -> (N) EmbeddedComment via `author_id`
- User (1) -> (N) EmbeddedLink via `creator_id`
- CardDocument (1) -> (N) EmbeddedComment (card-local)
- CardDocument (N) <-> (N) CardDocument via EmbeddedLink logical graph

---

## State/Transition Notes

- Card update: title/body change -> update `updated_at`.
- Comment add/delete: mutate parent card metadata -> update parent `updated_at`.
- Link add/delete: mutate involved card metadata/index representation -> update involved card `updated_at`.
- Card delete: removes card file and all incident logical links/comments.

---

## Migration Invariants

- Card count preserved.
- Total logical link count preserved.
- Total comment count preserved.
- API visible fields remain unchanged where possible.
