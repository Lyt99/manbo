# Quickstart — Manbo Zettelkasten

## Prerequisites

- Python 3.12+ with [uv](https://docs.astral.sh/uv/)
- Node.js 20+ with npm

## 1. Backend setup

```bash
cd backend
uv sync
```

## 2. Frontend setup

```bash
cd frontend
npm install
```

## 3. Start the backend

```bash
cd backend
uv run uvicorn app.main:app --reload
# API available at http://localhost:8000/api
```

## 4. Start the frontend (separate terminal)

```bash
cd frontend
npm run dev
# App available at http://localhost:5173
```

## 5. First-time setup

On a fresh install, open `http://localhost:5173`. The app automatically redirects to the **Admin Setup** page.

Enter a username and password to create the first administrator account. After submitting you will be redirected to the login page.

> **No manual seeding required.** The UI handles first-time setup automatically.

## 6. Login

On the login page, enter the username and password you created in step 5.

## 7. Run backend tests

```bash
cd backend
uv run pytest -v
```

## Project structure

```
backend/           Python FastAPI server
  src/app/
    auth/          Password hashing + session utilities
    models/        Pydantic models (User, Session, Card, Link, Comment)
    storage/       File-system persistence (atomic write pattern)
    routers/       FastAPI route handlers (auth, system, users, cards, ...)
    config.py      Data directory paths
    dependencies.py  Session-cookie auth dependency
    main.py        App factory + lifespan + CORS
  data/            Runtime data (gitignored except .gitkeep)
    users.json     User accounts (includes password_hash)
    sessions.json  Active login sessions
  tests/           pytest test suite

frontend/          React + TypeScript + TailwindCSS
  src/
    api/           fetch wrappers (auth, cards, links, comments, users)
    components/
      auth/        LoginPage, AdminSetupPage
      cards/       Card list, detail, editor
      graph/       Graph view
      layout/      Sidebar, Header
      users/       AdminPanel
    context/       AuthContext (session-aware, logout support)
    hooks/         useCards, useCard, useGraph, useCurrentUser
    types/         TypeScript interfaces
    App.tsx        Router + app shell (setup/login/app routing)
```
