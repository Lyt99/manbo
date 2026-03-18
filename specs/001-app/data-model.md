# Data Model: Luhmann Zettelkasten Web App

**Feature**: 001-app
**Date**: 2026-03-08

---

## Entities

### User

Represents a team member pre-configured by an admin. No password — identity is asserted by selecting from the list.

| Field        | Type   | Constraints                                  |
|--------------|--------|----------------------------------------------|
| `id`         | string | UUID v4, unique, immutable, system-generated |
| `username`   | string | Unique, URL-safe slug, set by admin           |
| `display_name` | string | Human-readable name shown in the UI         |
| `is_admin`   | boolean | Whether this user can manage the user list  |
| `created_at` | string | ISO 8601 datetime                            |

**Stored in**: `data/users.json` as a JSON array of User objects.

**Constraints**:
- `username` must be unique across all users.
- At least one user with `is_admin: true` must exist.
- Deleting a user does not delete their cards or comments (orphaned ownership).

---

### Card (Zettel)

An atomic note. The core entity of the Zettelkasten.

| Field         | Type   | Constraints                                        |
|---------------|--------|----------------------------------------------------|
| `id`          | string | UUID v4, unique, immutable, system-generated       |
| `title`       | string | Required, non-empty, max 300 characters            |
| `body`        | string | Optional, Markdown content                         |
| `owner_id`    | string | References `User.id`; immutable after creation     |
| `created_at`  | string | ISO 8601 datetime; set on creation, immutable      |
| `updated_at`  | string | ISO 8601 datetime; updated on every title/body edit |

**Stored in**: `data/cards/{id}.json` — one file per card.

**Constraints**:
- `title` is required.
- `owner_id` is set to the creating user's ID and cannot change.
- Deleting a card cascades: removes all Links where `card_a_id` or `card_b_id` matches, and removes the corresponding comment file `data/comments/{id}.json`.

**State transitions**:
```
[created] → [edited]* → [deleted]
                ↑
           (any number of edits by owner only)
```

---

### Link (Connection)

A bidirectional conceptual connection between two cards.

| Field       | Type   | Constraints                                             |
|-------------|--------|---------------------------------------------------------|
| `id`        | string | UUID v4, unique, immutable, system-generated            |
| `card_a_id` | string | References `Card.id`; stored as the lexically smaller ID |
| `card_b_id` | string | References `Card.id`; stored as the lexically larger ID  |
| `creator_id`| string | References `User.id`; immutable after creation          |
| `created_at`| string | ISO 8601 datetime                                       |

**Stored in**: `data/links/links.json` — a single JSON array of all Link objects.

**Constraints**:
- `card_a_id != card_b_id` (no self-links).
- The pair `(card_a_id, card_b_id)` must be unique (no duplicate links). Canonical ordering (smaller UUID first) ensures this check is consistent regardless of which order the user specifies the cards.
- `creator_id` is set to the creating user's ID and cannot change.
- Only the user whose `id` matches `creator_id` may delete the link.
- When a Card is deleted, all Links referencing that card's ID are deleted.

---

### Comment

A non-editable remark by any user appended to a card.

| Field       | Type   | Constraints                                      |
|-------------|--------|--------------------------------------------------|
| `id`        | string | UUID v4, unique, immutable, system-generated     |
| `card_id`   | string | References `Card.id`; immutable                  |
| `author_id` | string | References `User.id`; immutable                  |
| `body`      | string | Required, non-empty, plain text (no Markdown)    |
| `created_at`| string | ISO 8601 datetime; immutable                     |

**Stored in**: `data/comments/{card_id}.json` — a JSON array of Comment objects for that card.

**Constraints**:
- `body` is required and non-empty.
- Comments cannot be edited after creation.
- Only the user whose `id` matches `author_id` may delete the comment.
- When a Card is deleted, its comment file is deleted entirely.

---

## File Storage Layout

```
data/
│
├── users.json                  # Array of User objects
│
├── cards/
│   ├── {uuid}.json             # Individual Card object
│   ├── {uuid}.json
│   └── ...
│
├── links/
│   └── links.json              # Array of all Link objects
│
└── comments/
    ├── {card-uuid}.json        # Array of Comment objects for that card
    ├── {card-uuid}.json
    └── ...
```

---

## Relationships

```
User ──────────────────── owns ─────────────────────── Card (1 user → many cards)
User ──────────────────── creates ──────────────────── Link (1 user → many links)
User ──────────────────── authors ──────────────────── Comment (1 user → many comments)
Card ────── card_a ─────── Link ────── card_b ──────── Card (many-to-many via Link)
Card ──────────────────── has ───────────────────────── Comment (1 card → many comments)
```

---

## Sample JSON Representations

### users.json
```json
[
  {
    "id": "a1b2c3d4-...",
    "username": "alice",
    "display_name": "Alice Chen",
    "is_admin": true,
    "created_at": "2026-03-08T10:00:00Z"
  },
  {
    "id": "e5f6g7h8-...",
    "username": "bob",
    "display_name": "Bob Wang",
    "is_admin": false,
    "created_at": "2026-03-08T10:01:00Z"
  }
]
```

### data/cards/{id}.json
```json
{
  "id": "c9d0e1f2-...",
  "title": "The Principle of Atomicity",
  "body": "Each Zettel should contain **exactly one idea**.\n\nThis keeps notes reusable and linkable.",
  "owner_id": "a1b2c3d4-...",
  "created_at": "2026-03-08T11:00:00Z",
  "updated_at": "2026-03-08T11:30:00Z"
}
```

### data/links/links.json
```json
[
  {
    "id": "l1m2n3o4-...",
    "card_a_id": "c9d0e1f2-...",
    "card_b_id": "f3g4h5i6-...",
    "creator_id": "e5f6g7h8-...",
    "created_at": "2026-03-08T12:00:00Z"
  }
]
```

### data/comments/{card_id}.json
```json
[
  {
    "id": "cm1d2e3f-...",
    "card_id": "c9d0e1f2-...",
    "author_id": "e5f6g7h8-...",
    "body": "This connects well to the concept of evergreen notes.",
    "created_at": "2026-03-08T13:00:00Z"
  }
]
```

---

## Concurrency & Integrity Notes

- File writes use atomic write patterns: write to `{file}.tmp`, then rename to `{file}` to prevent partial writes.
- `links.json` is a shared file; concurrent writes are serialized by the backend (single-process FastAPI).
- Card files are independent and can be read in parallel safely.
- Search (FR-010) is performed in-memory after loading all card files on each request. For ≤1,000 cards this is acceptable; files can be cached in memory by the backend between requests.
