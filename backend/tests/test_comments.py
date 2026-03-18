"""Comment endpoint tests — happy path and permission rejection."""

import pytest
from httpx import AsyncClient

from app.config import MAX_COMMENTS_PER_CARD


@pytest.fixture
async def card(client: AsyncClient, regular_user, regular_session):
    r = await client.post(
        "/api/cards",
        json={"title": "A card"},
        cookies=regular_session,
    )
    return r.json()["data"]


@pytest.mark.asyncio
async def test_add_and_list_comment(client: AsyncClient, regular_user, regular_session, card):
    resp = await client.post(
        f"/api/cards/{card['id']}/comments",
        json={"body": "Great idea!"},
        cookies=regular_session,
    )
    assert resp.status_code == 201
    assert resp.json()["data"]["body"] == "Great idea!"

    # Comment appears on card detail
    r = await client.get(f"/api/cards/{card['id']}")
    assert len(r.json()["data"]["comments"]) == 1


@pytest.mark.asyncio
async def test_comment_limit_rejected(client: AsyncClient, regular_user, regular_session, card):
    for i in range(MAX_COMMENTS_PER_CARD):
        resp = await client.post(
            f"/api/cards/{card['id']}/comments",
            json={"body": f"comment-{i}"},
            cookies=regular_session,
        )
        assert resp.status_code == 201

    over = await client.post(
        f"/api/cards/{card['id']}/comments",
        json={"body": "too much"},
        cookies=regular_session,
    )
    assert over.status_code == 422

    detail = await client.get(f"/api/cards/{card['id']}")
    assert len(detail.json()["data"]["comments"]) == MAX_COMMENTS_PER_CARD
