"""Graph router — GET /api/graph for visualization layer."""

from typing import Optional
from fastapi import APIRouter, Query

from app.storage.cards import list_cards
from app.storage.links import read_links
from app.storage.users import read_users

router = APIRouter(tags=["graph"])


@router.get("/graph")
async def get_graph(owner_id: Optional[str] = Query(None)):
    cards = list_cards()
    links = read_links()
    users_map = {u.id: u for u in read_users()}

    if owner_id:
        card_ids = {c.id for c in cards if c.owner_id == owner_id}
        cards = [c for c in cards if c.id in card_ids]
        links = [lnk for lnk in links if lnk.card_a_id in card_ids and lnk.card_b_id in card_ids]

    nodes = [
        {
            "id": c.id,
            "title": c.title,
            "owner_id": c.owner_id,
            "owner_display_name": users_map[c.owner_id].display_name if c.owner_id in users_map else "Unknown",
        }
        for c in cards
    ]
    edges = [
        {"id": lnk.id, "source": lnk.card_a_id, "target": lnk.card_b_id}
        for lnk in links
        if lnk.direction != "inbound"
    ]
    return {"data": {"nodes": nodes, "edges": edges}}
