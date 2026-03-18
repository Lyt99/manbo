"""Cards router — full CRUD for /api/cards."""

import random
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_current_user
from app.models.card import Card, CardCreate, CardUpdate
from app.models.user import User
from app.storage.cards import delete_card, list_cards, read_card, write_card
from app.storage.comments import delete_comments
from app.storage.links import read_links, write_links
from app.storage.users import find_user, read_users

router = APIRouter(tags=["cards"])


def _enrich(card: Card, links: list, users_map: dict) -> dict:
    owner = users_map.get(card.owner_id)
    link_count = sum(1 for lnk in links if card.id in (lnk.card_a_id, lnk.card_b_id))
    return {
        **card.model_dump(),
        "owner_display_name": owner.display_name if owner else "Unknown",
        "link_count": link_count,
    }


@router.get("/cards")
async def list_cards_endpoint(
    owner_id: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
):
    cards = list_cards()
    all_links = read_links()
    users_map = {u.id: u for u in read_users()}

    if owner_id:
        cards = [c for c in cards if c.owner_id == owner_id]
    if q:
        q_lower = q.lower()
        cards = [c for c in cards if q_lower in c.title.lower() or q_lower in c.body.lower()]

    cards.sort(key=lambda c: c.updated_at, reverse=True)
    return {"data": [_enrich(c, all_links, users_map) for c in cards]}


@router.get("/cards/random")
async def random_cards(count: int = Query(default=5, ge=1)):
    cards = list_cards()
    all_links = read_links()
    users_map = {u.id: u for u in read_users()}
    selected = random.sample(cards, min(count, len(cards)))
    return {"data": [_enrich(c, all_links, users_map) for c in selected]}


@router.get("/cards/{card_id}")
async def get_card(card_id: str):
    card = read_card(card_id)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card not found"},
        )
    from app.storage.comments import read_comments

    all_links = read_links()
    users_map = {u.id: u for u in read_users()}
    card_links = [lnk for lnk in all_links if card_id in (lnk.card_a_id, lnk.card_b_id)]

    linked = []
    for lnk in card_links:
        if lnk.card_a_id == card_id:
            direction = "outbound"
            other_id = lnk.card_b_id
        else:
            direction = "inbound"
            other_id = lnk.card_a_id
        other = read_card(other_id)
        owner = users_map.get(other.owner_id) if other else None
        linked.append({
            "link_id": lnk.id,
            "direction": direction,
            "linked_card_id": other_id,
            "linked_card_title": other.title if other else "[Deleted]",
            "linked_card_owner_display_name": owner.display_name if owner else "Unknown",
            "creator_id": lnk.creator_id,
            "created_at": lnk.created_at,
        })

    comments_raw = read_comments(card_id)
    comments = []
    for c in comments_raw:
        author = users_map.get(c.author_id)
        comments.append({
            **c.model_dump(),
            "author_display_name": author.display_name if author else "Unknown",
        })

    owner = users_map.get(card.owner_id)
    result = {
        **card.model_dump(),
        "owner_display_name": owner.display_name if owner else "Unknown",
        "link_count": len(card_links),
        "links": linked,
        "comments": comments,
    }
    return {"data": result}


@router.post("/cards", status_code=status.HTTP_201_CREATED)
async def create_card(body: CardCreate, current_user: User = Depends(get_current_user)):
    if not body.title.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "UNPROCESSABLE", "message": "Title is required"},
        )
    card = Card(title=body.title.strip(), body=body.body, owner_id=current_user.id)
    write_card(card)
    owner = find_user(current_user.id)
    return {"data": {**card.model_dump(), "owner_display_name": owner.display_name if owner else "Unknown", "link_count": 0}}


@router.put("/cards/{card_id}")
async def update_card(
    card_id: str,
    body: CardUpdate,
    current_user: User = Depends(get_current_user),
):
    card = read_card(card_id)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card not found"},
        )
    if card.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only the card owner can edit this card"},
        )
    if body.title is not None:
        card.title = body.title.strip()
    if body.body is not None:
        card.body = body.body
    card.updated_at = datetime.now(timezone.utc).isoformat()
    write_card(card)
    owner = find_user(card.owner_id)
    all_links = read_links()
    link_count = sum(1 for lnk in all_links if card_id in (lnk.card_a_id, lnk.card_b_id))
    return {"data": {**card.model_dump(), "owner_display_name": owner.display_name if owner else "Unknown", "link_count": link_count}}


@router.delete("/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_card_endpoint(
    card_id: str,
    current_user: User = Depends(get_current_user),
):
    card = read_card(card_id)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card not found"},
        )
    if card.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only the card owner can delete this card"},
        )
    # Cascade: remove links involving this card
    all_links = read_links()
    remaining_links = [lnk for lnk in all_links if card_id not in (lnk.card_a_id, lnk.card_b_id)]
    write_links(remaining_links)
    # Cascade: remove comments for this card
    delete_comments(card_id)
    delete_card(card_id)
