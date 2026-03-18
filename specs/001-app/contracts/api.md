# API Contracts: Luhmann Zettelkasten Web App

**Feature**: 001-app
**Date**: 2026-03-08
**Base URL**: `http://localhost:8000/api`
**Format**: JSON request/response bodies. All timestamps are ISO 8601 UTC strings.

---

## Authentication

All mutating endpoints (`POST`, `PUT`, `DELETE`) require an `X-User-ID` header containing the authenticated user's UUID. The server validates this ID exists in `users.json`. Read-only endpoints (`GET`) do not require authentication.

```
X-User-ID: {user-uuid}
```

---

## Common Response Formats

### Success
```json
{ "data": { ... } }
```

### Error
```json
{ "error": { "code": "ERROR_CODE", "message": "Human-readable message" } }
```

### Common Error Codes
| Code | HTTP Status | Meaning |
|------|-------------|---------|
| `NOT_FOUND` | 404 | Resource does not exist |
| `FORBIDDEN` | 403 | User does not have permission for this action |
| `CONFLICT` | 409 | Duplicate resource (e.g., link already exists) |
| `UNPROCESSABLE` | 422 | Validation failure (missing required field, etc.) |
| `UNAUTHORIZED` | 401 | Missing or invalid `X-User-ID` header on mutating request |

---

## Users

### `GET /users`
List all users.

**Response 200**:
```json
{
  "data": [
    {
      "id": "string (UUID)",
      "username": "string",
      "display_name": "string",
      "is_admin": false,
      "created_at": "string (ISO 8601)"
    }
  ]
}
```

---

### `POST /users`
Create a new user. Requires caller to be an admin (`is_admin: true`).

**Request**:
```json
{
  "username": "string (required, unique, URL-safe)",
  "display_name": "string (required)",
  "is_admin": false
}
```

**Response 201**: Returns the created User object.

**Errors**: `CONFLICT` if username already taken, `FORBIDDEN` if caller is not admin.

---

### `DELETE /users/{user_id}`
Remove a user. Requires caller to be an admin. Cards and comments owned by the user remain.

**Response 204**: No content.

**Errors**: `NOT_FOUND`, `FORBIDDEN` if not admin.

---

## Cards

### `GET /cards`
List all cards, sorted by `updated_at` descending.

**Query parameters**:
- `owner_id` (optional): Filter cards by owner UUID.
- `q` (optional): Full-text search string matched against `title` and `body`.

**Response 200**:
```json
{
  "data": [
    {
      "id": "string (UUID)",
      "title": "string",
      "body": "string (Markdown)",
      "owner_id": "string (UUID)",
      "owner_display_name": "string",
      "created_at": "string",
      "updated_at": "string",
      "link_count": 0
    }
  ]
}
```

Note: `link_count` is computed on the fly from `links.json`. `owner_display_name` is resolved from `users.json`.

---

### `GET /cards/random`
Return a random selection of cards (default: 5).

**Query parameters**:
- `count` (optional, integer, default 5): Number of cards to return. Capped at total card count.

**Response 200**: Same structure as `GET /cards` but unordered.

---

### `GET /cards/{card_id}`
Get a single card by ID.

**Response 200**:
```json
{
  "data": {
    "id": "string",
    "title": "string",
    "body": "string",
    "owner_id": "string",
    "owner_display_name": "string",
    "created_at": "string",
    "updated_at": "string",
    "links": [
      {
        "link_id": "string",
        "linked_card_id": "string",
        "linked_card_title": "string",
        "linked_card_owner_display_name": "string",
        "creator_id": "string",
        "created_at": "string"
      }
    ],
    "comments": [
      {
        "id": "string",
        "author_id": "string",
        "author_display_name": "string",
        "body": "string",
        "created_at": "string"
      }
    ]
  }
}
```

**Errors**: `NOT_FOUND`.

---

### `POST /cards`
Create a new card. Requires `X-User-ID`.

**Request**:
```json
{
  "title": "string (required, max 300 chars)",
  "body": "string (optional, Markdown)"
}
```

**Response 201**: Returns the created Card object (without links/comments).

**Errors**: `UNPROCESSABLE` if title is missing or empty, `UNAUTHORIZED`.

---

### `PUT /cards/{card_id}`
Update a card's title and/or body. Only the card owner may call this.

**Request** (all fields optional, but at least one must be present):
```json
{
  "title": "string (optional)",
  "body": "string (optional)"
}
```

**Response 200**: Returns the updated Card object.

**Errors**: `NOT_FOUND`, `FORBIDDEN` if caller is not the owner, `UNAUTHORIZED`.

---

### `DELETE /cards/{card_id}`
Delete a card and cascade: removes all associated links and comments. Only the card owner may call this.

**Response 204**: No content.

**Errors**: `NOT_FOUND`, `FORBIDDEN` if caller is not the owner, `UNAUTHORIZED`.

---

## Links

### `GET /links`
List all links.

**Query parameters**:
- `card_id` (optional): Return only links involving this card.

**Response 200**:
```json
{
  "data": [
    {
      "id": "string",
      "card_a_id": "string",
      "card_b_id": "string",
      "creator_id": "string",
      "creator_display_name": "string",
      "created_at": "string"
    }
  ]
}
```

---

### `POST /links`
Create a new link between two cards. Requires `X-User-ID`.

**Request**:
```json
{
  "card_a_id": "string (required)",
  "card_b_id": "string (required)"
}
```

**Response 201**: Returns the created Link object.

**Errors**:
- `UNPROCESSABLE` if `card_a_id == card_b_id` (self-link).
- `CONFLICT` if link between these two cards already exists.
- `NOT_FOUND` if either card does not exist.
- `UNAUTHORIZED`.

---

### `DELETE /links/{link_id}`
Remove a link. Only the link creator may call this.

**Response 204**: No content.

**Errors**: `NOT_FOUND`, `FORBIDDEN` if caller is not the link creator, `UNAUTHORIZED`.

---

## Comments

### `POST /cards/{card_id}/comments`
Add a comment to a card. Requires `X-User-ID`.

**Request**:
```json
{
  "body": "string (required, non-empty)"
}
```

**Response 201**: Returns the created Comment object:
```json
{
  "data": {
    "id": "string",
    "card_id": "string",
    "author_id": "string",
    "author_display_name": "string",
    "body": "string",
    "created_at": "string"
  }
}
```

**Errors**: `NOT_FOUND` if card doesn't exist, `UNPROCESSABLE` if body is empty, `UNAUTHORIZED`.

---

### `DELETE /cards/{card_id}/comments/{comment_id}`
Delete a comment. Only the comment author may call this.

**Response 204**: No content.

**Errors**: `NOT_FOUND`, `FORBIDDEN` if caller is not the author, `UNAUTHORIZED`.

---

## Graph

### `GET /graph`
Return all graph data (nodes + edges) for the visualization layer.

**Query parameters**:
- `owner_id` (optional): Filter to show only nodes owned by this user (edges between filtered nodes only).

**Response 200**:
```json
{
  "data": {
    "nodes": [
      {
        "id": "string (card UUID)",
        "title": "string",
        "owner_id": "string",
        "owner_display_name": "string"
      }
    ],
    "edges": [
      {
        "id": "string (link UUID)",
        "source": "string (card UUID)",
        "target": "string (card UUID)"
      }
    ]
  }
}
```

Note: This endpoint is optimized for the graph view — it returns only the fields needed for rendering, not full card bodies.
