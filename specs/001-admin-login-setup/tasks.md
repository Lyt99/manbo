# Tasks: Admin Login & First-Time Setup

**Input**: Design documents from `/specs/001-admin-login-setup/`
**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, contracts/ ✓, quickstart.md ✓

**Tests**: Not explicitly requested — no test tasks included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add the new dependency and initialize new data files/modules without breaking existing functionality.

- [X] T001 Add `passlib[bcrypt]` to `backend/pyproject.toml` dependencies and run `uv sync` in `backend/`
- [X] T002 [P] Create `backend/src/app/auth/` package with empty `__init__.py`
- [X] T003 [P] Create `frontend/src/components/auth/` directory (no files yet — placeholder for US1/US2)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure — password hashing, session storage, updated User model, and the auth dependency change — that MUST be complete before any user story can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T004 Implement password hashing utilities in `backend/src/app/auth/password.py`: `hash_password(plain: str) -> str` and `verify_password(plain: str, hashed: str) -> bool` using `passlib.context.CryptContext` with bcrypt scheme
- [X] T005 [P] Add `password_hash: str` field to `User` model in `backend/src/app/models/user.py`; add `UserCreateWithPassword` Pydantic model with `username`, `password`, `password_confirm` fields and a `@model_validator` that checks passwords match and meet strength requirements (`len >= 8`, at least one letter, at least one digit)
- [X] T006 [P] Create `Session` Pydantic model in `backend/src/app/models/session.py` with fields: `token: str`, `user_id: str`, `created_at: str`, `expires_at: str`
- [X] T007 Add `SESSIONS_FILE` path to `backend/src/app/config.py`: `SESSIONS_FILE = DATA_DIR / "sessions.json"`
- [X] T008 Create session storage module `backend/src/app/storage/sessions.py` with functions: `read_sessions() -> list[Session]`, `write_sessions(sessions)`, `create_session(user_id: str) -> Session` (generates UUID token, sets `expires_at` to 8 hours from now), `find_session(token: str) -> Session | None` (returns `None` if expired), `delete_session(token: str) -> None`, `delete_sessions_for_user(user_id: str) -> None`
- [X] T009 Update `backend/src/app/main.py` lifespan to initialize `sessions.json` if absent (write `[]`), and import + register the new `auth` and `system` routers (stub files acceptable at this point)
- [X] T010 Replace `backend/src/app/dependencies.py` `get_current_user` to read the `session` cookie (FastAPI `Cookie` parameter), look up the session via `find_session`, resolve the user via `find_user`, and raise HTTP 401 if any step fails; keep the function signature the same so all existing routes continue to work
- [X] T011 Update `backend/tests/conftest.py` fixtures: add a helper that calls `POST /api/auth/login` and returns the resulting `Set-Cookie` header string, and update `admin_user` / `regular_user` fixtures to also write `password_hash` using `hash_password("password123")` so login works in tests; update the `client` fixture to expose a `logged_in_client(user_fixture)` helper that pre-sets the session cookie

**Checkpoint**: Foundation ready — password hashing works, session model exists, auth dependency reads from cookie, existing tests compile (may fail until test fixtures are fully wired, but no import errors).

---

## Phase 3: User Story 1 — First-Time System Setup (Priority: P1) 🎯 MVP

**Goal**: When no admin account exists, the system redirects all users to an admin creation page. After submission the account is persisted and the setup page becomes inaccessible.

**Independent Test**: Start the app with an empty `data/users.json`. Open `http://localhost:5173` — the browser should land on `/setup`. Fill in a valid username and password, submit, and be redirected to `/login`. Navigating back to `/setup` should redirect to `/login`.

### Implementation for User Story 1

- [X] T012 [US1] Create `backend/src/app/routers/system.py` with `GET /api/system/status` returning `{"data": {"setup_required": bool}}` — `setup_required` is `True` when `read_users()` returns an empty list; no auth required
- [X] T013 [US1] Create `backend/src/app/routers/auth.py` with `POST /api/auth/setup` endpoint: validate the `UserCreateWithPassword` body, check that `read_users()` is empty (raise HTTP 409 `SETUP_ALREADY_DONE` if not), hash the password, persist a new `User` with `is_admin=True` and `password_hash` set, return HTTP 201 with the user data (excluding `password_hash`)
- [X] T014 [US1] Add `setup_required` check middleware / dependency to all existing protected routes in `backend/src/app/dependencies.py`: if `read_users()` is empty and the request is not to `/api/auth/setup` or `/api/system/status`, raise HTTP 403 `SETUP_REQUIRED`
- [X] T015 [P] [US1] Create `frontend/src/api/auth.ts` with functions: `getSystemStatus() -> Promise<{setup_required: boolean}>` (`GET /api/system/status`, no auth), `setupAdmin(data: {username, password, password_confirm}) -> Promise<User>` (`POST /api/auth/setup`)
- [X] T016 [US1] Create `frontend/src/components/auth/AdminSetupPage.tsx`: a centered form with username, password, and confirm-password fields; on submit call `setupAdmin()`; show field-level validation errors from API; on success navigate to `/login`; if `setup_required` is `false` on load, redirect to `/login`
- [X] T017 [US1] Update `frontend/src/context/AuthContext.tsx`: on initial mount call `getSystemStatus()`; if `setup_required` is `true` set a `setupRequired` boolean in context state; expose `setupRequired` to consumers
- [X] T018 [US1] Update `frontend/src/App.tsx`: add `/setup` route rendering `<AdminSetupPage>`; in `AppShell`, if `setupRequired` is `true`, render `<Navigate to="/setup" replace />`; if not authenticated and `setupRequired` is `false`, render `<Navigate to="/login" replace />`

**Checkpoint**: Fresh-install flow end-to-end — open app with empty data directory, complete admin setup, get redirected to login page. Direct navigation to `/setup` after setup completes redirects to `/login`.

---

## Phase 4: User Story 2 — Username & Password Login (Priority: P2)

**Goal**: Users can log in with a username and password, receive a session cookie, and access the app. Failed attempts show a non-revealing error.

**Independent Test**: With an admin account already created (from US1), open `http://localhost:5173/login`, enter correct credentials, and be redirected into the app. Enter wrong credentials and see "Invalid username or password" without indication of which field failed.

### Implementation for User Story 2

- [X] T019 [US2] Add `POST /api/auth/login` to `backend/src/app/routers/auth.py`: accept `{username, password}`, find user by username, verify password with `verify_password()`, raise HTTP 401 `INVALID_CREDENTIALS` if either step fails (same error regardless of which failed), check `read_users()` not empty (raise HTTP 403 `SETUP_REQUIRED` if empty), create session with `create_session(user.id)`, set `Set-Cookie: session=<token>; HttpOnly; SameSite=Lax; Path=/; Max-Age=28800` on the response, return user data (excluding `password_hash`)
- [X] T020 [US2] Add `GET /api/auth/me` to `backend/src/app/routers/auth.py`: validate session cookie via `get_current_user` dependency, return current user data (excluding `password_hash`)
- [X] T021 [P] [US2] Add `login(data: {username, password}) -> Promise<User>` and `getMe() -> Promise<User>` functions to `frontend/src/api/auth.ts`
- [X] T022 [US2] Create `frontend/src/components/auth/LoginPage.tsx`: a centered form with username and password fields; on submit call `login()`; on success call `setCurrentUser(user)` from `AuthContext` and navigate to `/`; on `INVALID_CREDENTIALS` error display "Invalid username or password"; if already authenticated on load, redirect to `/`
- [X] T023 [US2] Update `frontend/src/context/AuthContext.tsx`: on initial mount (after setup check), call `getMe()` to restore session from cookie — if successful set `currentUser`; if 401 leave `currentUser` as null; replace the `localStorage.setItem("userId", ...)` logic with no-op (session is managed by cookie)
- [X] T024 [US2] Add `/login` route to `frontend/src/App.tsx` rendering `<LoginPage>`; update `AppShell` so the unauthenticated → `/login` redirect is in place

**Checkpoint**: Full login flow end-to-end — user visits app, is redirected to `/login`, enters valid credentials, lands in the app, refreshes the page and remains logged in (session restored from cookie).

---

## Phase 5: User Story 3 — Logout (Priority: P3)

**Goal**: An authenticated user can log out, terminating the session and returning to the login page. Protected pages are inaccessible after logout.

**Independent Test**: Log in, click logout in the header, confirm redirect to `/login`, attempt to navigate back to `/cards` — should redirect to `/login` again.

### Implementation for User Story 3

- [X] T025 [US3] Add `POST /api/auth/logout` to `backend/src/app/routers/auth.py`: require a valid session cookie via `get_current_user` dependency, call `delete_session(token)`, clear the cookie by setting `Set-Cookie: session=; Max-Age=0; Path=/`, return HTTP 204
- [X] T026 [P] [US3] Add `logout() -> Promise<void>` function to `frontend/src/api/auth.ts` (`POST /api/auth/logout`)
- [X] T027 [US3] Update `frontend/src/context/AuthContext.tsx`: add `logout()` method that calls `api.logout()`, then sets `currentUser` to `null`
- [X] T028 [US3] Add a logout button to `frontend/src/components/layout/Header.tsx`: calls `logout()` from `AuthContext` on click; no confirmation dialog needed

**Checkpoint**: Full auth lifecycle end-to-end — setup → login → use app → logout → redirected to login → protected routes inaccessible.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Clean up the old auth mechanism, update documentation, and ensure consistency across the codebase.

- [X] T029 Remove `LoginPicker` from routing in `frontend/src/App.tsx` and delete `frontend/src/components/users/LoginPicker.tsx` (replaced by `LoginPage`)
- [X] T030 [P] Update `frontend/src/api/client.ts`: remove the `X-User-ID` header injection (the `getUserId()` function and all header insertion logic); ensure `requiresAuth` parameter either is removed or simply raises if no session is present (which the backend now handles via cookie)
- [X] T031 [P] Update the `frontend/src/api/users.ts` `createUser` and `deleteUser` calls to remove any explicit auth header passing (now handled by cookie automatically)
- [X] T032 Update `frontend/src/types/index.ts` (or wherever `User` type is defined): remove `id` from what's stored in localStorage if still referenced; ensure `User` type does not include `password_hash`
- [X] T033 Update `backend/src/app/routers/users.py` `list_users` response to omit `password_hash` from all returned user objects (use a `UserPublic` response model without that field)
- [X] T034 Update repo root `quickstart.md` to reflect the new setup flow (replace the manual curl/Python seed instructions with the UI-based first-time setup instructions from `specs/001-admin-login-setup/quickstart.md`)
- [X] T035 [P] Run `cd backend && uv run pytest -v` and fix any remaining test failures from the auth mechanism change

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user stories**
- **User Story phases (3–5)**: All depend on Phase 2 completion
  - US1, US2, US3 can proceed in priority order (or in parallel if staffed, since they touch different files)
- **Polish (Phase 6)**: Depends on all user story phases being complete

### User Story Dependencies

- **US1 (P1 — First-Time Setup)**: Starts after Phase 2; no dependency on US2/US3
- **US2 (P2 — Login)**: Starts after Phase 2; the login endpoint depends on having a user with `password_hash` (created by US1 at runtime, but not a code dependency)
- **US3 (P3 — Logout)**: Starts after Phase 2; requires the session cookie set by US2's login endpoint to exist at runtime, but no code dependency on US2 tasks

### Within Each User Story

- Backend route tasks before frontend tasks that call them
- `auth.ts` API wrapper before the React component that uses it
- `AuthContext` update before `App.tsx` routing that reads from it

### Parallel Opportunities

- T002 and T003 (Phase 1) can run in parallel
- T005 and T006 (Phase 2) can run in parallel (different model files)
- Within US1: T012, T013, T014 are backend; T015 is frontend API — T015 and T012/T013 can run in parallel
- Within US2: T019, T020 are backend; T021 is frontend API wrapper — T021 can run parallel to T019/T020
- Within US3: T025 is backend; T026 is frontend API wrapper — run in parallel
- T029, T030, T031 (Phase 6) can all run in parallel

---

## Parallel Example: User Story 2

```
# Run in parallel (different files):
T019 — POST /auth/login endpoint in backend/src/app/routers/auth.py
T021 — login() wrapper in frontend/src/api/auth.ts

# After T019 and T021 complete:
T020 — GET /auth/me endpoint in backend/src/app/routers/auth.py
T022 — LoginPage component in frontend/src/components/auth/LoginPage.tsx
T023 — AuthContext session restore in frontend/src/context/AuthContext.tsx
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (first-time admin setup)
4. **STOP and VALIDATE**: Fresh install → `/setup` page → create admin → redirect to `/login`
5. Demo if ready (note: login page not yet implemented — manual `POST /api/auth/login` via curl works)

### Incremental Delivery

1. Phase 1 + Phase 2 → Foundation ready
2. Phase 3 (US1) → First-time setup works end-to-end → Demo
3. Phase 4 (US2) → Full login/session flow → Demo
4. Phase 5 (US3) → Logout works → Complete auth lifecycle
5. Phase 6 → Polish and cleanup

### Single-Developer Sequence

```
T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011
→ T012 → T013 → T014 → T015 → T016 → T017 → T018   [US1 done]
→ T019 → T020 → T021 → T022 → T023 → T024           [US2 done]
→ T025 → T026 → T027 → T028                          [US3 done]
→ T029 → T030 → T031 → T032 → T033 → T034 → T035    [Polish done]
```

---

## Notes

- `[P]` tasks operate on different files — safe to run in parallel with other `[P]` tasks in the same phase
- `password_hash` must never be returned in API responses — enforced via a `UserPublic` response model (T033)
- The `session` cookie carries the auth token; `localStorage` usage is removed (T030, T032)
- The existing `X-User-ID` header mechanism is fully replaced — no backwards compatibility needed (pre-release app)
- Stop at each **Checkpoint** to validate the story independently before proceeding
