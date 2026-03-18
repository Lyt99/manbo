# Tasks: Luhmann Zettelkasten Web App

**Input**: Design documents from `/specs/001-app/`
**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, contracts/api.md ✓

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure for backend and frontend.

- [X] T001 Create backend project structure: `backend/src/app/`, `backend/src/app/models/`, `backend/src/app/storage/`, `backend/src/app/routers/`, `backend/tests/`, `backend/data/`
- [X] T002 Initialize backend Python project with uv: create `backend/pyproject.toml` with FastAPI, uvicorn, aiofiles, python-multipart, pytest, pytest-asyncio, httpx dependencies
- [X] T003 [P] Create frontend project structure via Vite: run `npm create vite@latest frontend -- --template react-ts` and verify `frontend/package.json` is created
- [X] T004 [P] Install frontend dependencies: React 18, TailwindCSS 3, Vite 5, Cytoscape.js, react-cytoscapejs, cytoscape-fcose, @uiw/react-md-editor in `frontend/package.json`
- [X] T005 [P] Configure TailwindCSS: create `frontend/tailwind.config.ts` and update `frontend/src/index.css` with Tailwind directives
- [X] T006 [P] Configure Vite proxy: update `frontend/vite.config.ts` to proxy `/api` requests to `http://localhost:8000`
- [X] T007 [P] Create `backend/data/.gitkeep` and add `backend/data/*.json`, `backend/data/cards/`, `backend/data/links/`, `backend/data/comments/` to `.gitignore`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core backend infrastructure that ALL user stories depend on.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T008 Create config module: `backend/src/app/config.py` — `DATA_DIR` path constant, subdirectory constants for `cards/`, `links/`, `comments/`
- [X] T009 Create FastAPI app factory with CORS and startup hook: `backend/src/app/main.py` — initialize `data/` directory tree on startup, register all routers, configure CORS for `http://localhost:5173`
- [X] T010 [P] Create Pydantic User model: `backend/src/app/models/user.py` — fields: `id`, `username`, `display_name`, `is_admin`, `created_at`
- [X] T011 [P] Create Pydantic Card model: `backend/src/app/models/card.py` — fields: `id`, `title`, `body`, `owner_id`, `created_at`, `updated_at`; request/response variants
- [X] T012 [P] Create Pydantic Link model: `backend/src/app/models/link.py` — fields: `id`, `card_a_id`, `card_b_id`, `creator_id`, `created_at`; request variant
- [X] T013 [P] Create Pydantic Comment model: `backend/src/app/models/comment.py` — fields: `id`, `card_id`, `author_id`, `body`, `created_at`; request variant
- [X] T014 Implement atomic file write helper and user storage: `backend/src/app/storage/users.py` — `read_users()`, `write_users()` with atomic write-then-rename pattern
- [X] T015 [P] Implement card storage: `backend/src/app/storage/cards.py` — `read_card(id)`, `write_card(card)`, `delete_card(id)`, `list_cards()` with atomic writes
- [X] T016 [P] Implement link storage: `backend/src/app/storage/links.py` — `read_links()`, `write_links(links)` with atomic write; `links.json` single-file pattern
- [X] T017 [P] Implement comment storage: `backend/src/app/storage/comments.py` — `read_comments(card_id)`, `write_comments(card_id, comments)`, `delete_comments(card_id)` with atomic writes
- [X] T018 Implement auth dependency: `backend/src/app/dependencies.py` — `get_current_user()` reads `X-User-ID` header, validates UUID exists in `users.json`, returns User or raises HTTP 401
- [X] T019 Create frontend TypeScript types: `frontend/src/types/index.ts` — interfaces matching all API response shapes (User, Card, CardDetail, Link, Comment, GraphData, ApiResponse, ApiError)
- [X] T020 Create frontend API base client: `frontend/src/api/client.ts` — fetch wrapper that injects `X-User-ID` header from localStorage, handles JSON parsing, throws structured errors
- [X] T021 Create AuthContext: `frontend/src/context/AuthContext.tsx` — reads/writes `localStorage` userId; exposes `currentUser`, `setCurrentUser`; wraps app with LoginPicker guard
- [X] T022 Create `useCurrentUser` hook: `frontend/src/hooks/useCurrentUser.ts` — returns current user from AuthContext
- [X] T023 Create frontend app shell: `frontend/src/App.tsx` — React Router setup with routes for card list, card detail, card editor, graph view, random browse, admin panel; wrap with AuthContext

**Checkpoint**: Foundation ready — all four storage layers, auth dependency, frontend types, and app shell in place.

---

## Phase 3: User Story 1 — Create and Manage Cards (Priority: P1) 🎯 MVP

**Goal**: Users can create, view, edit, and delete their own Zettelkasten cards with Markdown content and live preview.

**Independent Test**: Create a card → verify it appears in the card list → edit its content → confirm changes persist → delete it → confirm removal from list.

### Implementation for User Story 1

- [X] T024 [P] [US1] Implement users router: `backend/src/app/routers/users.py` — `GET /users`, `POST /users` (admin only), `DELETE /users/{user_id}` (admin only); wire into main.py
- [X] T025 [P] [US1] Implement cards router: `backend/src/app/routers/cards.py` — `GET /cards` (with `owner_id` and `q` query params, sorted by `updated_at` desc, includes `link_count` and `owner_display_name`), `GET /cards/random` (count param, default 5), `GET /cards/{card_id}` (with links+comments), `POST /cards`, `PUT /cards/{card_id}` (owner only), `DELETE /cards/{card_id}` (owner only, cascades links and comments); wire into main.py
- [X] T026 [US1] Add card API functions: `frontend/src/api/cards.ts` — `listCards(params?)`, `getCard(id)`, `createCard(data)`, `updateCard(id, data)`, `deleteCard(id)`, `getRandomCards(count?)`
- [X] T027 [US1] Add user API functions: `frontend/src/api/users.ts` — `listUsers()`, `createUser(data)`, `deleteUser(id)`
- [X] T028 [US1] Create `useCards` hook: `frontend/src/hooks/useCards.ts` — fetches card list, exposes search/filter state, refetch function
- [X] T029 [US1] Create `useCard` hook: `frontend/src/hooks/useCard.ts` — fetches single card by ID, exposes refetch function
- [X] T030 [US1] Create LoginPicker component: `frontend/src/components/users/LoginPicker.tsx` — fetches `GET /users`, renders selectable user list, stores chosen user ID in AuthContext/localStorage
- [X] T031 [US1] Create layout components: `frontend/src/components/layout/Sidebar.tsx` (navigation links to list/graph/random/admin) and `frontend/src/components/layout/Header.tsx` (displays current user display name)
- [X] T032 [US1] Create CardItem component: `frontend/src/components/cards/CardItem.tsx` — renders card title, owner display name, updated_at, link_count; links to CardDetail
- [X] T033 [US1] Create CardList component: `frontend/src/components/cards/CardList.tsx` — renders list of CardItem, search input (client-side filter on title+body), owner filter dropdown, "New Card" button, empty state when no cards
- [X] T034 [US1] Create CardEditor component: `frontend/src/components/cards/CardEditor.tsx` — form with title input and `@uiw/react-md-editor` split-pane body; handles both create (`POST /cards`) and edit (`PUT /cards/{id}`); redirects to CardDetail on save
- [X] T035 [US1] Create CardDetail component: `frontend/src/components/cards/CardDetail.tsx` — renders Markdown body (react-md-editor preview mode), owner display, dates, links list (placeholder for US2), comment thread (placeholder for US4), edit/delete buttons visible only to owner; delete triggers confirmation and redirect to list

**Checkpoint**: User Story 1 fully functional — card CRUD with Markdown editing, list view with search, owner-only edit/delete controls.

---

## Phase 4: User Story 2 — Link Cards Together (Priority: P2)

**Goal**: Any user can create bidirectional links between cards; only the link creator can remove them.

**Independent Test**: Create two cards → link Card A to Card B → verify link appears on both cards → remove the link → confirm it disappears from both.

### Implementation for User Story 2

- [X] T036 [US2] Implement links router: `backend/src/app/routers/links.py` — `GET /links` (with `card_id` query param), `POST /links` (canonical ID ordering, duplicate + self-link validation), `DELETE /links/{link_id}` (creator only); wire into main.py
- [X] T037 [US2] Add link API functions: `frontend/src/api/links.ts` — `listLinks(params?)`, `createLink(data)`, `deleteLink(id)`
- [X] T038 [US2] Create LinkPicker component: `frontend/src/components/links/LinkPicker.tsx` — modal with search input to find cards by title, calls `POST /links` on selection, shows error if duplicate or self-link
- [X] T039 [US2] Wire links into CardDetail: update `frontend/src/components/cards/CardDetail.tsx` — render links list with linked card title, owner, and navigable link; show "Remove" button only if `currentUser.id === link.creator_id`; add "Link to card" button that opens LinkPicker

**Checkpoint**: User Story 2 functional — links created, displayed on both ends, removable by creator only.

---

## Phase 5: User Story 3 — Browse Cards in List View (Priority: P3)

**Goal**: All cards from all users visible in a scrollable, searchable, filterable list sorted by most recently modified.

**Independent Test**: Create several cards as different users → open list view → verify all cards appear sorted by `updated_at` desc → search by keyword → verify filtering → click a card → verify it opens.

### Implementation for User Story 3

- [X] T040 [P] [US3] Verify `GET /cards` query params work end-to-end: confirm `q` (full-text against title+body) and `owner_id` filter both return correct results from `backend/src/app/routers/cards.py`
- [X] T041 [US3] Wire owner filter dropdown in CardList: update `frontend/src/components/cards/CardList.tsx` — populate owner filter dropdown from `GET /users`; pass `owner_id` param to `listCards()` when a filter is selected; clear filter shows all users' cards

**Checkpoint**: User Story 3 functional — list view shows all cards, search and owner filter work, cards sorted by recency.

---

## Phase 6: User Story 4 — Visualize Card Relationships as a Graph (Priority: P4)

**Goal**: Interactive graph view with cards as nodes and links as edges; zoom/pan; node click navigates to card.

**Independent Test**: Create several cards with links → open graph view → verify nodes and edges render → click a node → verify navigation to card detail → zoom and pan.

### Implementation for User Story 4

- [X] T042 [US4] Implement graph router: `backend/src/app/routers/graph.py` — `GET /graph` with optional `owner_id` filter; returns `{nodes: [{id, title, owner_id, owner_display_name}], edges: [{id, source, target}]}`; wire into main.py
- [X] T043 [US4] Add graph API function: `frontend/src/api/graph.ts` — `getGraph(params?)` with optional `owner_id` param
- [X] T044 [US4] Create `useGraph` hook: `frontend/src/hooks/useGraph.ts` — fetches graph data, exposes owner filter state and refetch function
- [X] T045 [US4] Create GraphView component: `frontend/src/components/graph/GraphView.tsx` — Cytoscape.js with fCoSE layout via react-cytoscapejs; nodes labeled with card title + owner; edges from link data; on node click navigate to CardDetail; owner filter dropdown; zoom/pan controls (zoom in, zoom out, fit-to-screen buttons); empty state when no cards

**Checkpoint**: User Story 4 functional — graph renders cards and links, filters by owner, node click navigates, zoom/pan works.

---

## Phase 7: User Story 5 — Random Card Browsing (Priority: P5)

**Goal**: Users can discover forgotten notes by viewing and refreshing a random selection of cards.

**Independent Test**: Create 10+ cards → open random browse → verify a random subset (5 by default) appears → click shuffle → verify different cards shown → click a card → verify it opens.

### Implementation for User Story 5

- [X] T046 [US5] Create RandomBrowse component: `frontend/src/components/cards/RandomBrowse.tsx` — calls `GET /cards/random?count=5` on mount; renders cards as CardItem components; "Shuffle" button re-fetches; card click navigates to CardDetail; empty state when no cards exist; handles case where total cards < 5

**Checkpoint**: User Story 5 functional — random browse displays cards, shuffle refreshes selection, empty state handled.

---

## Phase 8: Comments — Supporting Feature for US1/US2

**Goal**: Any user can add non-editable comments to any card; only the author can delete their own comment.

**Independent Test**: Open a card → add a comment → verify it appears with author name and date → delete the comment as the author → verify removal; confirm another user cannot delete the comment.

### Implementation for Comments

- [X] T047 [P] Implement comments router: `backend/src/app/routers/comments.py` — `POST /cards/{card_id}/comments` (any authenticated user), `DELETE /cards/{card_id}/comments/{comment_id}` (author only); wire into main.py
- [X] T048 [P] Add comment API functions: `frontend/src/api/comments.ts` — `addComment(cardId, data)`, `deleteComment(cardId, commentId)`
- [X] T049 Create CommentThread component: `frontend/src/components/comments/CommentThread.tsx` — renders comment list (author display name, body, date); "Delete" button visible only to `currentUser.id === comment.author_id`; add comment text input form; wire into CardDetail

**Checkpoint**: Comments functional — add comment on any card, delete own comment, immutable after posting.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Admin panel, error handling, edge cases, and production-readiness.

- [X] T050 Create AdminPanel component: `frontend/src/components/users/AdminPanel.tsx` — list all users, "Add User" form (calls `POST /users`), "Delete" button per user (calls `DELETE /users/{id}`); only visible/accessible when `currentUser.is_admin === true`; wire into App.tsx router
- [X] T051 [P] Add error boundaries: wrap major route components in `frontend/src/App.tsx` with React error boundaries; display user-friendly fallback UI on render errors
- [X] T052 [P] Add API error toast notifications: create `frontend/src/components/layout/Toast.tsx` — display transient error messages on API failures (especially file write errors); ensure unsaved editor content is preserved on error
- [X] T053 [P] Add empty states: confirm all views (CardList, GraphView, RandomBrowse) show helpful empty state with "Create your first card" guidance when no cards exist
- [X] T054 [P] Handle edge cases in backend: confirm `backend/src/app/routers/cards.py` — card delete cascades links and comments; `backend/src/app/routers/links.py` — validates both cards exist before creating link; prevents self-link (card_a_id == card_b_id); prevents duplicate (canonical ordering check)
- [X] T055 Verify atomic write pattern in all storage modules: review `backend/src/app/storage/*.py` — every write uses write-to-tmp-then-rename pattern
- [X] T056 Create `backend/tests/conftest.py` with pytest fixtures: temp `data/` directory, `AsyncClient` test client pointing to app
- [X] T057 [P] Write backend happy-path tests: `backend/tests/test_cards.py`, `backend/tests/test_links.py`, `backend/tests/test_comments.py`, `backend/tests/test_users.py` — one happy-path test and one permission-rejection test per router
- [X] T058 Create `quickstart.md` in repo root: setup and run instructions (uv sync, npm install, start backend, start frontend, seed first admin user)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 — **BLOCKS all user stories**
- **US1 (Phase 3)**: Depends on Phase 2 — Core CRUD; no story dependencies
- **US2 (Phase 4)**: Depends on Phase 2; integrates with US1 (cards must exist)
- **US3 (Phase 5)**: Depends on Phase 2; integrates with US1 (cards must exist) — largely already complete via Phase 3
- **US4 (Phase 6)**: Depends on Phase 2; integrates with US1 + US2 (cards + links must exist)
- **US5 (Phase 7)**: Depends on Phase 2; integrates with US1 (cards must exist)
- **Comments (Phase 8)**: Depends on Phase 3 (US1 CardDetail); integrates with US1
- **Polish (Phase 9)**: Depends on all desired stories being complete

### User Story Dependencies

- **US1 (P1)**: Independent after Phase 2 — foundational card CRUD
- **US2 (P2)**: Requires cards to exist (US1 data); LinkPicker depends on CardDetail from US1
- **US3 (P3)**: Requires cards to exist (US1 data); CardList already built in US1 — only owner filter wiring needed
- **US4 (P4)**: Requires cards + links (US1 + US2 data)
- **US5 (P5)**: Requires cards to exist (US1 data)
- **Comments**: Requires CardDetail from US1

### Within Each Phase

- Backend router before frontend API module
- Frontend API module before hooks
- Hooks before components
- Models before storage before routers (all done in Phase 2)

### Parallel Opportunities per Story

- **Phase 2**: T010–T013 (all four Pydantic models) can run in parallel; T015–T017 (card/link/comment storage) can run in parallel
- **Phase 3**: T024 (users router) and T025 (cards router) can run in parallel; T026 (card API) and T027 (users API) can run in parallel; T032 (CardItem) and T031 (layout) can run in parallel
- **Phase 8**: T047 (comments router) and T048 (comment API) can run in parallel
- **Phase 9**: T051, T052, T053, T054, T055, T057 can all run in parallel

---

## Parallel Example: Phase 2 (Foundational)

```bash
# Run all four Pydantic model tasks in parallel:
Task T010: Create User model in backend/src/app/models/user.py
Task T011: Create Card model in backend/src/app/models/card.py
Task T012: Create Link model in backend/src/app/models/link.py
Task T013: Create Comment model in backend/src/app/models/comment.py

# Then run storage layer in parallel:
Task T015: Implement card storage in backend/src/app/storage/cards.py
Task T016: Implement link storage in backend/src/app/storage/links.py
Task T017: Implement comment storage in backend/src/app/storage/comments.py
```

## Parallel Example: Phase 3 (User Story 1)

```bash
# Run backend routers in parallel:
Task T024: Implement users router in backend/src/app/routers/users.py
Task T025: Implement cards router in backend/src/app/routers/cards.py

# Run frontend API modules in parallel:
Task T026: Add card API functions in frontend/src/api/cards.ts
Task T027: Add user API functions in frontend/src/api/users.ts

# Run frontend components in parallel:
Task T031: Create layout components in frontend/src/components/layout/
Task T032: Create CardItem in frontend/src/components/cards/CardItem.tsx
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (card CRUD + Markdown editor + list view)
4. **STOP and VALIDATE**: Create cards, edit them, delete them, verify list view and search
5. Deploy/demo if ready — this is a working note-taking app

### Incremental Delivery

1. Setup + Foundational → Backend API + frontend shell ready
2. US1 → Card CRUD with Markdown, list view (MVP!)
3. US2 → Card linking with LinkPicker
4. US3 → List view filters (mostly done in US1, just owner filter wiring)
5. US4 → Graph visualization
6. US5 → Random browse
7. Comments → Comment threads on cards
8. Polish → Admin panel, error handling, tests, quickstart

### Parallel Team Strategy

With two developers after Phase 2 completion:

- **Developer A**: US1 (backend cards router + frontend CardList/CardEditor/CardDetail)
- **Developer B**: US2 (backend links router + frontend LinkPicker)
- Then converge: US4 graph view (uses both cards and links)

---

## Notes

- [P] tasks = different files, no dependencies on concurrent tasks
- [Story] label maps task to specific user story for traceability
- Each user story phase is independently completable and testable
- Commit after each task or logical group
- Stop at each checkpoint to validate the story independently
- Atomic write pattern (`write .tmp → rename`) is **mandatory** for all storage writes
- `X-User-ID` header validation is required on all `POST`, `PUT`, `DELETE` endpoints
- Card ownership check (`owner_id == current_user.id`) required before edit/delete
- Link canonical ordering (`min(a,b)`, `max(a,b)`) required before duplicate check
