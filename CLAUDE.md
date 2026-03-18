# manbo Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-03-08

## Active Technologies
- Python 3.12 (backend), TypeScript / React 18 (frontend) + FastAPI 0.115, passlib[bcrypt] (new), react-router-dom 6 (existing), Vite + Tailwind (existing) (001-admin-login-setup)
- File-system JSON (existing pattern) — `data/users.json` (extended), `data/sessions.json` (new) (001-admin-login-setup)
- Python 3.12 (backend), TypeScript/React 18 (frontend) + FastAPI 0.115, Pydantic v2, existing React/Vite stack (001-admin-login-setup)
- File system; card files in Markdown (`data/cards/*.md`) with embedded metadata for links/comments (001-admin-login-setup)
- Python 3.12（后端）、TypeScript + React 18（前端） + FastAPI、Pydantic v2、现有前端 API 层（fetch 封装） (001-inline-card-relations)
- 文件系统（`data/cards/*.md`） (001-inline-card-relations)

- Python 3.12 (backend), TypeScript/Node 20 (frontend build) (001-app)

## Project Structure

```text
backend/
frontend/
tests/
```

## Commands

cd src; pytest; ruff check .

## Code Style

Python 3.12 (backend), TypeScript/Node 20 (frontend build): Follow standard conventions

## Recent Changes
- 001-inline-card-relations: Added Python 3.12（后端）、TypeScript + React 18（前端） + FastAPI、Pydantic v2、现有前端 API 层（fetch 封装）
- 001-admin-login-setup: Added Python 3.12 (backend), TypeScript/React 18 (frontend) + FastAPI 0.115, Pydantic v2, existing React/Vite stack
- 001-admin-login-setup: Added Python 3.12 (backend), TypeScript / React 18 (frontend) + FastAPI 0.115, passlib[bcrypt] (new), react-router-dom 6 (existing), Vite + Tailwind (existing)


<!-- MANUAL ADDITIONS START -->
- Frontend package manager: use `pnpm` (do not use `npm`).
<!-- MANUAL ADDITIONS END -->
