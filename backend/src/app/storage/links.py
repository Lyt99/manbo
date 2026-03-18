"""Links storage backed by card-inline markdown documents."""

from __future__ import annotations

from app.models.link import Link
from app.storage.cards import list_cards, read_card, write_card


def _canonical_pair(a: str, b: str) -> tuple[str, str]:
    return tuple(sorted((a, b)))


def read_links() -> list[Link]:
    links: list[Link] = []
    seen_ids: set[str] = set()

    for card in list_cards():
        for lnk in card.links:
            if lnk.id in seen_ids:
                continue
            if lnk.direction == "inbound":
                continue
            seen_ids.add(lnk.id)
            links.append(lnk)

    return links


def write_links(links: list[Link]) -> None:
    cards = {c.id: c for c in list_cards()}

    for c in cards.values():
        c.links = []

    for lnk in links:
        card_a = cards.get(lnk.card_a_id)
        card_b = cards.get(lnk.card_b_id)
        if not card_a or not card_b:
            continue

        outbound = Link(
            id=lnk.id,
            card_a_id=lnk.card_a_id,
            card_b_id=lnk.card_b_id,
            creator_id=lnk.creator_id,
            created_at=lnk.created_at,
            direction="outbound",
            target_card_id=lnk.card_b_id,
        )
        inbound = Link(
            id=lnk.id,
            card_a_id=lnk.card_a_id,
            card_b_id=lnk.card_b_id,
            creator_id=lnk.creator_id,
            created_at=lnk.created_at,
            direction="inbound",
            target_card_id=lnk.card_a_id,
        )

        card_a.links.append(outbound)
        card_b.links.append(inbound)

    for card in cards.values():
        write_card(card)


def find_link(link_id: str) -> Link | None:
    return next((lnk for lnk in read_links() if lnk.id == link_id), None)


def links_for_card(card_id: str) -> list[Link]:
    card = read_card(card_id)
    if not card:
        return []
    return list(card.links)
