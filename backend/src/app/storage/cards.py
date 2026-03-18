"""Card file read/write operations — one Markdown file per card."""

from __future__ import annotations

import json
import os
from pathlib import Path

from app.config import CARDS_DIR, CARD_EXTENSION
from app.models.card import Card
from app.storage.card_markdown import parse_card_markdown, render_card_markdown


def _atomic_write(path: Path, data: str) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, path)


def _card_path(card_id: str) -> Path:
    return CARDS_DIR / f"{card_id}{CARD_EXTENSION}"


def _legacy_card_path(card_id: str) -> Path:
    return CARDS_DIR / f"{card_id}.json"


def read_legacy_card(card_id: str) -> Card | None:
    path = _legacy_card_path(card_id)
    if not path.exists():
        return None
    return Card(**json.loads(path.read_text(encoding="utf-8")))


def read_card(card_id: str) -> Card | None:
    md_path = _card_path(card_id)
    if md_path.exists():
        return parse_card_markdown(md_path.read_text(encoding="utf-8"))

    legacy = read_legacy_card(card_id)
    if legacy:
        return legacy
    return None


def write_card(card: Card) -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    _atomic_write(_card_path(card.id), render_card_markdown(card))


def delete_card(card_id: str) -> bool:
    path = _card_path(card_id)
    legacy_path = _legacy_card_path(card_id)

    removed = False
    if path.exists():
        path.unlink()
        removed = True
    if legacy_path.exists():
        legacy_path.unlink()
        removed = True
    return removed


def list_cards() -> list[Card]:
    if not CARDS_DIR.exists():
        return []

    cards_by_id: dict[str, Card] = {}

    for f in CARDS_DIR.glob("*.json"):
        try:
            card = Card(**json.loads(f.read_text(encoding="utf-8")))
            cards_by_id[card.id] = card
        except Exception:
            pass

    for f in CARDS_DIR.glob(f"*{CARD_EXTENSION}"):
        try:
            card = parse_card_markdown(f.read_text(encoding="utf-8"))
            cards_by_id[card.id] = card
        except Exception:
            pass

    return list(cards_by_id.values())
