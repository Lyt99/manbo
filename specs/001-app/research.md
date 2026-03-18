# Research: Luhmann Zettelkasten Web App

**Feature**: 001-app
**Date**: 2026-03-08

---

## Decision 1: Backend Framework

**Decision**: Python + FastAPI + uv (package manager)

**Rationale**: Specified by user. FastAPI provides automatic OpenAPI docs, async support, and Pydantic-based request/response validation out of the box. `uv` is the fastest modern Python package manager with lock file support, replacing pip/poetry for this project.

**Alternatives considered**: Node.js/Express (rejected — user preference), Python/Django (overkill for a file-system app with no ORM needed).

---

## Decision 2: Frontend Framework

**Decision**: React + TailwindCSS (via Vite)

**Rationale**: Specified by user. React's component model and hook system are well-suited for complex interactive UIs (graph view, Markdown editor with preview, real-time filtering). TailwindCSS provides utility-first styling that pairs well with component-based architecture. Vite provides fast HMR and build tooling.

**Alternatives considered**: Vue, Svelte (rejected — user preference).

---

## Decision 3: Graph Visualization Library

**Decision**: Cytoscape.js + react-cytoscapejs

**Rationale**: Best overall choice for 500–1,000 node graphs. The v3.31.0 experimental WebGL renderer (January 2025) dramatically improves performance to 100+ FPS at 1,200 nodes. Unmatched breadth of built-in layout algorithms (fCoSE, Cola, Euler, Dagre). CSS-like styling makes displaying card title + owner on nodes straightforward.

**Alternatives considered**:
- **Sigma.js**: Fastest raw WebGL renderer but requires writing Canvas/WebGL custom draw code for styled node labels, and documentation is thinner.
- **React Flow**: Best React DX but explicitly not designed for 500+ nodes; DOM/SVG rendering doesn't scale.
- **D3.js / react-force-graph**: Good performance but limited to force-directed layouts only; custom node rendering requires manual Canvas callbacks.
- **vis-network**: Declining maintenance and slowest benchmarks — eliminated.

**Key packages**: `cytoscape`, `react-cytoscapejs`, `cytoscape-fcose`

---

## Decision 4: Markdown Editor with Live Preview

**Decision**: `@uiw/react-md-editor`

**Rationale**: Purpose-built React Markdown editor with built-in split-pane live preview. No additional wiring required. Supports syntax highlighting, toolbar, and fullscreen mode. Actively maintained with 2M+ weekly npm downloads. Renders with `markdown-it` under the hood.

**Alternatives considered**:
- **CodeMirror + react-markdown**: More flexible but requires manually assembling editor + preview pane and wiring state changes.
- **Milkdown**: WYSIWYG-style Markdown editor — heavier and more complex than needed.
- **Monaco Editor**: Code editor designed for IDEs, not Markdown authoring; overkill.

**Key packages**: `@uiw/react-md-editor`

---

## Decision 5: File System Storage Format

**Decision**: Directory-per-card with JSON files + separate relationship files

**Structure**:
```
data/
  users.json              # User list (admin-managed)
  cards/
    {card-id}.json        # One file per card (metadata + content)
  links/
    links.json            # All link records as a JSON array
  comments/
    {card-id}.json        # Comments per card as a JSON array
```

**Rationale**: Individual card files enable concurrent reads without locking the entire dataset. A single `links.json` keeps relationship traversal simple — with ≤1,000 cards, the links file stays small (well under 1 MB). Per-card comment files keep comment lookups O(1) by card ID. All data is human-readable and can be version-controlled with git.

**Alternatives considered**:
- **Single JSON file for all data**: Simple but creates write contention and makes individual card updates expensive (read-parse-write entire file).
- **Markdown files with YAML frontmatter**: More human-friendly but harder to query and parse; requires frontmatter parsing libraries.
- **SQLite**: Rejected per user requirement — no database.

---

## Decision 6: Testing Stack

**Decision**:
- **Backend**: `pytest` + `pytest-asyncio` + `httpx` (async test client for FastAPI)
- **Frontend**: `Vitest` + `@testing-library/react` + `Playwright` (E2E)

**Rationale**: `pytest` is the standard Python testing framework with excellent FastAPI integration via httpx's `AsyncClient`. Vitest shares Vite's configuration, making setup frictionless in a Vite+React project. Playwright provides robust cross-browser E2E testing for user flows.

**Alternatives considered**:
- **Jest** (frontend): Requires additional Babel/transform config in a Vite project; Vitest is the natural fit.
- **unittest** (backend): More verbose than pytest; no advantage for this use case.
- **Cypress** (E2E): Heavier than Playwright; Playwright's API is more modern and supports multiple browsers.

---

## Decision 7: Project Structure

**Decision**: Monorepo with `backend/` and `frontend/` directories at root

```
/
  backend/
    pyproject.toml        # uv-managed Python project
    src/
      app/
        main.py           # FastAPI app entry point
        routers/          # Route handlers (cards, links, comments, users)
        models/           # Pydantic models
        storage/          # File system read/write layer
  frontend/
    package.json          # Vite + React project
    src/
      components/         # React components
      hooks/              # Custom React hooks
      api/                # API client (fetch wrappers)
      pages/              # Page-level components
```

**Rationale**: Clean separation of concerns. Backend and frontend can be developed, tested, and started independently. No build coupling between the two.

---

## Decision 8: API Communication

**Decision**: REST over HTTP with JSON. Frontend uses native `fetch` with a thin client wrapper.

**Rationale**: FastAPI natively generates OpenAPI docs for REST endpoints. No GraphQL complexity needed for this domain. A thin fetch wrapper provides error handling and base URL configuration without adding a heavy client library.

**Alternatives considered**:
- **GraphQL**: Adds complexity without benefit for a well-defined CRUD domain.
- **tRPC**: Requires TypeScript on both sides; backend is Python.
- **Axios**: Unnecessary overhead when native fetch with async/await is sufficient.

---

## Decision 9: User Session Management

**Decision**: Session stored in `localStorage` (username key). No tokens, no cookies, no server-side session.

**Rationale**: The authentication model is a simple identity selector (no password). Storing the selected username in `localStorage` is the simplest mechanism that survives page refresh. The server validates that the claimed user exists in `users.json` on each mutating request. This is appropriate for a local team tool — not a public-facing application.

**Alternatives considered**:
- **JWT tokens**: Overkill for a no-password identity system.
- **Server-side session (cookies)**: Adds stateful session management complexity with no security benefit when there are no passwords.
