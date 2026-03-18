"""Card endpoint tests — happy path and permission rejection."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_and_get_card(client: AsyncClient, regular_user, regular_session):
    # Create
    resp = await client.post(
        "/api/cards", json={"title": "Hello"}, cookies=regular_session
    )
    assert resp.status_code == 201
    card = resp.json()["data"]
    assert card["title"] == "Hello"
    assert card["owner_id"] == regular_user["id"]

    # Get (public read)
    resp2 = await client.get(f"/api/cards/{card['id']}")
    assert resp2.status_code == 200
    assert resp2.json()["data"]["title"] == "Hello"


@pytest.mark.asyncio
async def test_update_card_only_owner(
    client: AsyncClient, admin_user, regular_user, admin_session, regular_session
):
    # Create as admin
    resp = await client.post(
        "/api/cards",
        json={"title": "Admin card"},
        cookies=admin_session,
    )
    card_id = resp.json()["data"]["id"]

    # Regular user cannot edit
    resp2 = await client.put(
        f"/api/cards/{card_id}",
        json={"title": "Hacked"},
        cookies=regular_session,
    )
    assert resp2.status_code == 403
    assert resp2.json()["detail"]["code"] == "FORBIDDEN"


@pytest.mark.asyncio
async def test_card_detail_contains_directional_links(client: AsyncClient, regular_user, regular_session):
    c1 = await client.post("/api/cards", json={"title": "A"}, cookies=regular_session)
    c2 = await client.post("/api/cards", json={"title": "B"}, cookies=regular_session)
    a = c1.json()["data"]["id"]
    b = c2.json()["data"]["id"]

    await client.post("/api/links", json={"card_a_id": a, "card_b_id": b}, cookies=regular_session)

    ra = await client.get(f"/api/cards/{a}")
    rb = await client.get(f"/api/cards/{b}")

    assert ra.status_code == 200
    assert rb.status_code == 200
    assert ra.json()["data"]["links"][0]["direction"] == "outbound"
    assert rb.json()["data"]["links"][0]["direction"] == "inbound"


@pytest.mark.asyncio
async def test_delete_card_only_owner(
    client: AsyncClient, admin_user, regular_user, admin_session, regular_session
):
    resp = await client.post(
        "/api/cards",
        json={"title": "To delete"},
        cookies=admin_session,
    )
    card_id = resp.json()["data"]["id"]

    # Other user cannot delete
    resp2 = await client.delete(f"/api/cards/{card_id}", cookies=regular_session)
    assert resp2.status_code == 403

    # Owner can delete
    resp3 = await client.delete(f"/api/cards/{card_id}", cookies=admin_session)
    assert resp3.status_code == 204
