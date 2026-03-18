# API Contracts: Authentication

**Feature**: 001-admin-login-setup
**Date**: 2026-03-15
**Base URL**: `/api`

---

## New Endpoints

### POST /api/auth/setup

**Purpose**: Create the first administrator account (first-time setup only).

**Authorization**: None required (unauthenticated).

**Precondition**: Zero users exist in the system.

**Request Body**:
```json
{
  "username": "admin",
  "password": "secret123",
  "password_confirm": "secret123"
}
```

| Field              | Type   | Required | Constraints                              |
|--------------------|--------|----------|------------------------------------------|
| `username`         | string | yes      | `^[a-zA-Z0-9_]{3,32}$`                  |
| `password`         | string | yes      | min 8 chars, ≥1 letter, ≥1 digit        |
| `password_confirm` | string | yes      | must equal `password`                    |

**Success Response** `201 Created`:
```json
{
  "data": {
    "id": "uuid",
    "username": "admin",
    "display_name": "admin",
    "is_admin": true,
    "created_at": "2026-03-15T10:00:00+00:00"
  }
}
```

**Error Responses**:

| Status | Code                  | Condition                                    |
|--------|-----------------------|----------------------------------------------|
| 400    | `VALIDATION_ERROR`    | Invalid username format or weak password     |
| 400    | `PASSWORD_MISMATCH`   | `password` ≠ `password_confirm`              |
| 409    | `SETUP_ALREADY_DONE`  | At least one user already exists             |

---

### POST /api/auth/login

**Purpose**: Authenticate a user with username and password, establish a session.

**Authorization**: None required.

**Request Body**:
```json
{
  "username": "admin",
  "password": "secret123"
}
```

| Field      | Type   | Required | Constraints |
|------------|--------|----------|-------------|
| `username` | string | yes      | non-empty   |
| `password` | string | yes      | non-empty   |

**Success Response** `200 OK`:

Sets `Set-Cookie: session=<token>; HttpOnly; SameSite=Lax; Path=/; Max-Age=28800`

```json
{
  "data": {
    "id": "uuid",
    "username": "admin",
    "display_name": "admin",
    "is_admin": true,
    "created_at": "2026-03-15T10:00:00+00:00"
  }
}
```

**Error Responses**:

| Status | Code               | Condition                                        |
|--------|--------------------|--------------------------------------------------|
| 400    | `VALIDATION_ERROR` | Missing username or password field               |
| 401    | `INVALID_CREDENTIALS` | Username not found or password incorrect      |
| 403    | `SETUP_REQUIRED`   | No users exist — first-time setup not completed  |

---

### POST /api/auth/logout

**Purpose**: Terminate the current session.

**Authorization**: Session cookie required.

**Request Body**: None.

**Success Response** `204 No Content`:

Clears the `session` cookie (`Max-Age=0`).

**Error Responses**:

| Status | Code            | Condition                     |
|--------|-----------------|-------------------------------|
| 401    | `UNAUTHORIZED`  | No valid session cookie       |

---

### GET /api/auth/me

**Purpose**: Return the currently authenticated user (used to restore session on page load).

**Authorization**: Session cookie required.

**Success Response** `200 OK`:
```json
{
  "data": {
    "id": "uuid",
    "username": "admin",
    "display_name": "admin",
    "is_admin": true,
    "created_at": "2026-03-15T10:00:00+00:00"
  }
}
```

**Error Responses**:

| Status | Code           | Condition                              |
|--------|----------------|----------------------------------------|
| 401    | `UNAUTHORIZED` | No session cookie or session expired   |

---

## Modified Endpoints

### All authenticated endpoints (existing)

**Change**: Authentication mechanism changes from `X-User-ID` header to `session` cookie.

**Before**: `GET /api/cards` with header `X-User-ID: <user-id>`

**After**: `GET /api/cards` with cookie `session=<token>`

The response shape and status codes for authenticated routes are **unchanged**.

---

## Cookie Specification

| Attribute  | Value         | Notes                                                    |
|------------|---------------|----------------------------------------------------------|
| Name       | `session`     | Fixed name                                               |
| HttpOnly   | true          | Not accessible from JavaScript                           |
| SameSite   | `Lax`         | CSRF protection for cross-site navigations               |
| Secure     | conditional   | Set when served over HTTPS; omitted in local dev (HTTP)  |
| Path       | `/`           | Sent with all requests                                   |
| Max-Age    | `28800`       | 8 hours in seconds                                       |

---

## System State Check Endpoint

### GET /api/system/status

**Purpose**: Let the frontend determine whether first-time setup is needed on app load.

**Authorization**: None required.

**Success Response** `200 OK`:
```json
{
  "data": {
    "setup_required": true
  }
}
```

| Field           | Type    | Values              | Description                              |
|-----------------|---------|---------------------|------------------------------------------|
| `setup_required`| boolean | `true` / `false`    | True when no users exist in the system   |
