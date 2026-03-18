# manbo

A [Luhmann Zettelkasten](https://en.wikipedia.org/wiki/Zettelkasten) web app for creating and linking notes (cards) with comments, bidirectional relationships, and graph visualization.

## Features

- **Cards** — Create and edit notes with a rich markdown editor
- **Card Relations** — Link cards bidirectionally to build a knowledge graph
- **Comments** — Threaded comments on each card
- **Graph View** — Interactive network visualization of card relationships
- **Authentication** — Session-based auth with bcrypt passwords
- **Portable storage** — Cards are plain markdown files readable in any editor

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.12, FastAPI 0.115, Pydantic v2, passlib[bcrypt] |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, React Router 6 |
| Editor | Tiptap |
| Graph | Cytoscape.js |
| Storage | File system (JSON + Markdown) |

## Getting Started

### Prerequisites

- Python 3.12+ with [`uv`](https://docs.astral.sh/uv/)
- Node.js 20+ with `pnpm`

### Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
# Runs at http://localhost:8000
```

### Frontend

```bash
cd frontend
pnpm install
pnpm dev
# Runs at http://localhost:5173
```

### First-time setup

1. Visit http://localhost:5173 — you'll be redirected to `/setup`
2. Create the admin account (password must be 8+ chars with at least one letter and one digit)
3. Log in and start adding cards

## Data Storage

All data is stored on the file system — no database required.

```
data/
├── users.json        # User accounts (bcrypt-hashed passwords)
├── sessions.json     # Active sessions
└── cards/*.md        # Card files with embedded metadata, comments, and links
```

Each card is a standalone markdown file:

```markdown
---
{"id": "...", "title": "My Note", "owner_id": "...", "created_at": "...", "updated_at": "..."}
---

Card body text here.

## Comments
<!-- comment id="..." author_id="..." created_at="..." -->
A comment on this card.

## Links
- {"id": "...", "card_a_id": "...", "card_b_id": "...", "created_at": "..."}
```

## Development

### Backend tests

```bash
cd backend
uv run pytest -v
uv run ruff check .
```

### Project structure

```
backend/
  src/app/
    main.py           # App factory
    config.py         # Data directory paths
    dependencies.py   # Auth dependency (get_current_user)
    models/           # Pydantic models (User, Card, Comment, Link, Session)
    routers/          # API routes (auth, cards, comments, links, graph, users)
    storage/          # File-based persistence layer
frontend/
  src/
    App.tsx           # Root router (setup → login → app)
    api/              # Fetch wrappers for each resource
    components/       # React components (cards, auth, graph, layout)
    context/          # AuthContext
    hooks/            # Data-fetching hooks
    types/            # TypeScript types
data/                 # Runtime data (gitignored in production)
specs/                # Feature specs and contracts
```
