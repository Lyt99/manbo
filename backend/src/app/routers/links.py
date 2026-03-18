"""Links router — GET/POST/DELETE /api/links."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional

from app.dependencies import get_current_user
from app.models.link import Link, LinkCreate
from app.models.user import User
from app.storage.cards import read_card
from app.storage.links import find_link, read_links, write_links
from app.storage.users import find_user, read_users

router = APIRouter(tags=["links"])


@router.get("/links")
async def list_links(card_id: Optional[str] = Query(None)):
    links = read_links()
    if card_id:
        links = [lnk for lnk in links if card_id in (lnk.card_a_id, lnk.card_b_id)]
    users_map = {u.id: u for u in read_users()}
    result = []
    for lnk in links:
        creator = users_map.get(lnk.creator_id)
        result.append({
            **lnk.model_dump(),
            "creator_display_name": creator.display_name if creator else "Unknown",
        })
    return {"data": result}


@router.post("/links", status_code=status.HTTP_201_CREATED)
async def create_link(body: LinkCreate, current_user: User = Depends(get_current_user)):
    # Prevent self-link
    if body.card_a_id == body.card_b_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "UNPROCESSABLE", "message": "A card cannot be linked to itself"},
        )
    # Verify both cards exist
    if not read_card(body.card_a_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card A not found"},
        )
    if not read_card(body.card_b_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card B not found"},
        )
    # Canonical ordering to detect duplicates reliably
    a, b = sorted([body.card_a_id, body.card_b_id])
    links = read_links()
    for lnk in links:
        la, lb = sorted([lnk.card_a_id, lnk.card_b_id])
        if la == a and lb == b:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"code": "CONFLICT", "message": "A link between these two cards already exists"},
            )
    new_link = Link(
        card_a_id=body.card_a_id,
        card_b_id=body.card_b_id,
        creator_id=current_user.id,
        direction="outbound",
        target_card_id=body.card_b_id,
    )
    links.append(new_link)
    write_links(links)
    creator = find_user(current_user.id)
    return {"data": {**new_link.model_dump(), "creator_display_name": creator.display_name if creator else "Unknown"}}


@router.delete("/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(link_id: str, current_user: User = Depends(get_current_user)):
    link = find_link(link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Link not found"},
        )
    if link.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only the link creator can remove this link"},
        )
    links = read_links()
    write_links([lnk for lnk in links if lnk.id != link_id])
