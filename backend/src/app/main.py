"""FastAPI application factory with CORS and startup directory initialization."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import (
    CARDS_DIR,
    DATA_DIR,
    SESSIONS_FILE,
    USERS_FILE,
)
from app.routers import auth, cards, comments, graph, links, system, users

# Optional static dir — present when running from the Docker image
_STATIC_DIR = Path(__file__).resolve().parent.parent.parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure data directory structure exists on startup
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("[]", encoding="utf-8")
    if not SESSIONS_FILE.exists():
        SESSIONS_FILE.write_text("[]", encoding="utf-8")
    yield


app = FastAPI(title="Manbo Zettelkasten API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(system.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(cards.router, prefix="/api")
app.include_router(links.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(graph.router, prefix="/api")

# Serve the pre-built frontend when the static/ directory is present (Docker image).
# Named assets are served directly; everything else falls back to index.html for
# React Router's client-side routing to work correctly.
if _STATIC_DIR.is_dir():
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        candidate = _STATIC_DIR / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_STATIC_DIR / "index.html")

    app.mount("/", StaticFiles(directory=_STATIC_DIR, html=True), name="static")
