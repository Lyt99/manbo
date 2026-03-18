"""User endpoint tests — happy path and permission rejection."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_users_unauthenticated(client: AsyncClient, regular_user):
    resp = await client.get("/api/users")
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


@pytest.mark.asyncio
async def test_create_user_admin_only(
    client: AsyncClient, admin_user, regular_user, admin_session, regular_session
):
    # Regular user cannot create user
    resp = await client.post(
        "/api/users",
        json={"username": "bob", "display_name": "Bob"},
        cookies=regular_session,
    )
    assert resp.status_code == 403

    # Admin can create user
    resp2 = await client.post(
        "/api/users",
        json={"username": "bob", "display_name": "Bob"},
        cookies=admin_session,
    )
    assert resp2.status_code == 201
    assert resp2.json()["data"]["username"] == "bob"


@pytest.mark.asyncio
async def test_delete_user_admin_only(
    client: AsyncClient, admin_user, regular_user, admin_session, regular_session
):
    # Regular user cannot delete
    resp = await client.delete(
        f"/api/users/{admin_user['id']}",
        cookies=regular_session,
    )
    assert resp.status_code == 403

    # Admin can delete regular user
    resp2 = await client.delete(
        f"/api/users/{regular_user['id']}",
        cookies=admin_session,
    )
    assert resp2.status_code == 204
