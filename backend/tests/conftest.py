"""Pytest fixtures — temp data directory + async test client."""

import json
import os
import pytest
import pytest_asyncio
from pathlib import Path
from httpx import AsyncClient, ASGITransport

import app.config as config


@pytest.fixture(autouse=True)
def temp_data_dir(tmp_path: Path, monkeypatch):
    """Redirect all storage paths to a fresh temp directory per test."""
    data_dir = tmp_path / "data"
    cards_dir = data_dir / "cards"
    links_dir = data_dir / "links"
    comments_dir = data_dir / "comments"

    for d in (cards_dir, links_dir, comments_dir):
        d.mkdir(parents=True)

    users_file = data_dir / "users.json"
    sessions_file = data_dir / "sessions.json"
    links_file = links_dir / "links.json"
    users_file.write_text("[]")
    sessions_file.write_text("[]")
    links_file.write_text("[]")

    monkeypatch.setattr(config, "DATA_DIR", data_dir)
    monkeypatch.setattr(config, "USERS_FILE", users_file)
    monkeypatch.setattr(config, "SESSIONS_FILE", sessions_file)
    monkeypatch.setattr(config, "CARDS_DIR", cards_dir)
    monkeypatch.setattr(config, "LEGACY_LINKS_FILE", links_file)
    monkeypatch.setattr(config, "LEGACY_COMMENTS_DIR", comments_dir)

    # Also patch storage modules that cached the path at import time
    import app.storage.users as su
    import app.storage.cards as sc
    import app.storage.links as sl
    import app.storage.comments as sco
    import app.storage.sessions as ss
    monkeypatch.setattr(su, "USERS_FILE", users_file)
    monkeypatch.setattr(sc, "CARDS_DIR", cards_dir)
    monkeypatch.setattr(sl, "read_card", sc.read_card)
    monkeypatch.setattr(sco, "read_card", sc.read_card)
    monkeypatch.setattr(ss, "SESSIONS_FILE", sessions_file)


@pytest_asyncio.fixture
async def client():
    from app.main import app as fastapi_app
    async with AsyncClient(transport=ASGITransport(app=fastapi_app), base_url="http://test") as ac:
        yield ac


@pytest.fixture
def admin_user(temp_data_dir):
    """Create and persist an admin user with a known password; return the user dict."""
    from app.auth.password import hash_password
    import app.config as cfg
    user = {
        "id": "00000000-0000-0000-0000-000000000001",
        "username": "admin",
        "display_name": "Admin User",
        "is_admin": True,
        "created_at": "2026-01-01T00:00:00+00:00",
        "password_hash": hash_password("password123"),
    }
    cfg.USERS_FILE.write_text(json.dumps([user]))
    return user


@pytest.fixture
def regular_user(temp_data_dir):
    """Create and persist a regular user with a known password; return the user dict."""
    from app.auth.password import hash_password
    import app.config as cfg
    user = {
        "id": "00000000-0000-0000-0000-000000000002",
        "username": "alice",
        "display_name": "Alice",
        "is_admin": False,
        "created_at": "2026-01-01T00:00:00+00:00",
        "password_hash": hash_password("password123"),
    }
    existing = json.loads(cfg.USERS_FILE.read_text())
    existing.append(user)
    cfg.USERS_FILE.write_text(json.dumps(existing))
    return user


@pytest_asyncio.fixture
async def admin_session(client: AsyncClient, admin_user):
    """Log in as admin and return cookies dict for use in requests."""
    resp = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    return dict(resp.cookies)


@pytest_asyncio.fixture
async def regular_session(client: AsyncClient, regular_user):
    """Log in as regular user and return cookies dict for use in requests."""
    resp = await client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    return dict(resp.cookies)
