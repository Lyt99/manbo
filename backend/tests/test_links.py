"""Link endpoint tests — happy path and permission rejection."""

import pytest
from httpx import AsyncClient


@pytest.fixture
async def two_cards(client: AsyncClient, regular_user, regular_session):
    r1 = await client.post("/api/cards", json={"title": "Card A"}, cookies=regular_session)
    r2 = await client.post("/api/cards", json={"title": "Card B"}, cookies=regular_session)
    return r1.json()["data"]["id"], r2.json()["data"]["id"]


@pytest.mark.asyncio
async def test_create_and_list_link(client: AsyncClient, regular_user, regular_session, two_cards):
    a, b = two_cards
    resp = await client.post(
        "/api/links",
        json={"card_a_id": a, "card_b_id": b},
        cookies=regular_session,
    )
    assert resp.status_code == 201
    link = resp.json()["data"]
    assert set([link["card_a_id"], link["card_b_id"]]) == {a, b}

    # Both cards should show the link with directions
    r = await client.get(f"/api/cards/{a}")
    assert len(r.json()["data"]["links"]) == 1
    assert r.json()["data"]["links"][0]["direction"] == "outbound"

    r2 = await client.get(f"/api/cards/{b}")
    assert len(r2.json()["data"]["links"]) == 1
    assert r2.json()["data"]["links"][0]["direction"] == "inbound"


@pytest.mark.asyncio
async def test_no_self_link(client: AsyncClient, regular_user, regular_session, two_cards):
    a, _ = two_cards
    resp = await client.post(
        "/api/links",
        json={"card_a_id": a, "card_b_id": a},
        cookies=regular_session,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_duplicate_link_rejected(client: AsyncClient, regular_user, regular_session, two_cards):
    a, b = two_cards
    await client.post("/api/links", json={"card_a_id": a, "card_b_id": b}, cookies=regular_session)
    resp = await client.post("/api/links", json={"card_a_id": a, "card_b_id": b}, cookies=regular_session)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_link_to_nonexistent_card_rejected(client: AsyncClient, regular_user, regular_session, two_cards):
    a, _ = two_cards
    resp = await client.post(
        "/api/links",
        json={"card_a_id": a, "card_b_id": "not-found"},
        cookies=regular_session,
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_link_only_creator(
    client: AsyncClient, admin_user, regular_user, admin_session, regular_session, two_cards
):
    a, b = two_cards
    resp = await client.post(
        "/api/links",
        json={"card_a_id": a, "card_b_id": b},
        cookies=regular_session,
    )
    link_id = resp.json()["data"]["id"]

    # Admin (non-creator) cannot delete
    resp2 = await client.delete(f"/api/links/{link_id}", cookies=admin_session)
    assert resp2.status_code == 403

    # Creator can delete
    resp3 = await client.delete(f"/api/links/{link_id}", cookies=regular_session)
    assert resp3.status_code == 204
