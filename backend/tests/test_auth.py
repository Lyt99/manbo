"""Auth endpoint tests — setup, login, logout, me."""

import pytest
from httpx import AsyncClient


# ── /api/system/status ────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_system_status_setup_required(client: AsyncClient):
    resp = await client.get("/api/system/status")
    assert resp.status_code == 200
    assert resp.json()["data"]["setup_required"] is True


@pytest.mark.asyncio
async def test_system_status_not_required_when_users_exist(client: AsyncClient, admin_user):
    resp = await client.get("/api/system/status")
    assert resp.status_code == 200
    assert resp.json()["data"]["setup_required"] is False


# ── POST /api/auth/setup ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_setup_creates_admin(client: AsyncClient):
    resp = await client.post(
        "/api/auth/setup",
        json={"username": "admin", "password": "secret12", "password_confirm": "secret12"},
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["username"] == "admin"
    assert data["is_admin"] is True
    assert "password_hash" not in data


@pytest.mark.asyncio
async def test_setup_blocked_when_users_exist(client: AsyncClient, admin_user):
    resp = await client.post(
        "/api/auth/setup",
        json={"username": "admin2", "password": "secret12", "password_confirm": "secret12"},
    )
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "SETUP_ALREADY_DONE"


@pytest.mark.asyncio
async def test_setup_rejects_weak_password(client: AsyncClient):
    resp = await client.post(
        "/api/auth/setup",
        json={"username": "admin", "password": "short", "password_confirm": "short"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_setup_rejects_mismatched_passwords(client: AsyncClient):
    resp = await client.post(
        "/api/auth/setup",
        json={"username": "admin", "password": "secret12", "password_confirm": "different1"},
    )
    assert resp.status_code == 422


# ── POST /api/auth/login ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, admin_user):
    resp = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "password123"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "admin"
    assert "password_hash" not in data
    assert "session" in resp.cookies


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, admin_user):
    resp = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "wrongpassword"},
    )
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_unknown_user(client: AsyncClient, admin_user):
    resp = await client.post(
        "/api/auth/login",
        json={"username": "nobody", "password": "password123"},
    )
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_login_setup_required(client: AsyncClient):
    resp = await client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "password123"},
    )
    assert resp.status_code == 403
    assert resp.json()["detail"]["code"] == "SETUP_REQUIRED"


# ── GET /api/auth/me ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_me_returns_current_user(client: AsyncClient, admin_user, admin_session):
    resp = await client.get("/api/auth/me", cookies=admin_session)
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "admin"
    assert "password_hash" not in resp.json()["data"]


@pytest.mark.asyncio
async def test_me_unauthenticated(client: AsyncClient, admin_user):
    resp = await client.get("/api/auth/me")
    assert resp.status_code == 401


# ── POST /api/auth/logout ─────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_logout_clears_session(client: AsyncClient, admin_user, admin_session):
    resp = await client.post("/api/auth/logout", cookies=admin_session)
    assert resp.status_code == 204

    # Session is gone — me returns 401
    resp2 = await client.get("/api/auth/me", cookies=admin_session)
    assert resp2.status_code == 401
