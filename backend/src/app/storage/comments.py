"""Comments storage backed by card-inline markdown documents."""

from __future__ import annotations

from app.models.comment import Comment
from app.storage.cards import read_card, write_card


def read_comments(card_id: str) -> list[Comment]:
    card = read_card(card_id)
    if not card:
        return []
    return list(card.comments)


def write_comments(card_id: str, comments: list[Comment]) -> None:
    card = read_card(card_id)
    if not card:
        return
    card.comments = list(comments)
    write_card(card)


def delete_comments(card_id: str) -> None:
    card = read_card(card_id)
    if not card:
        return
    card.comments = []
    write_card(card)
