"""Markdown serialization and parsing for card documents."""

from __future__ import annotations

import json
import re
from typing import Any

from app.models.card import Card
from app.models.comment import Comment
from app.models.link import Link


_META_START = "---"
_COMMENTS_HEADING = "## Comments"
_LINKS_HEADING = "## Links"


def _json_line(prefix: str, payload: dict[str, Any]) -> str:
    return f"{prefix}{json.dumps(payload, ensure_ascii=False)}"


def _render_comment(c: Comment) -> str:
    """Render a comment as an HTML comment (metadata) + plain text body line."""
    attrs = (
        f'id="{c.id}" '
        f'card_id="{c.card_id}" '
        f'author_id="{c.author_id}" '
        f'created_at="{c.created_at}"'
    )
    return f"<!-- comment {attrs} -->\n{c.body}"


def render_card_markdown(card: Card) -> str:
    meta = {
        "id": card.id,
        "title": card.title,
        "owner_id": card.owner_id,
        "created_at": card.created_at,
        "updated_at": card.updated_at,
    }

    body = card.body.rstrip("\n")

    sorted_comments = sorted(card.comments, key=lambda x: x.created_at)
    comment_blocks = [_render_comment(c) for c in sorted_comments]
    link_lines = [
        _json_line("- ", l.model_dump())
        for l in sorted(card.links, key=lambda x: x.created_at)
    ]

    comments_block = "\n\n".join(comment_blocks) if comment_blocks else "- (none)"
    links_block = "\n".join(link_lines) if link_lines else "- (none)"

    parts = [
        _META_START,
        json.dumps(meta, ensure_ascii=False),
        _META_START,
        body,
        "",
        _COMMENTS_HEADING,
        comments_block,
        "",
        _LINKS_HEADING,
        links_block,
        "",
    ]
    return "\n".join(parts)


def parse_card_markdown(raw: str) -> Card:
    lines = raw.splitlines()
    if len(lines) < 3 or lines[0].strip() != _META_START:
        raise ValueError("Invalid markdown card format: missing opening metadata marker")

    try:
        meta = json.loads(lines[1])
    except Exception as exc:
        raise ValueError("Invalid markdown card format: metadata JSON parse error") from exc

    if lines[2].strip() != _META_START:
        raise ValueError("Invalid markdown card format: missing closing metadata marker")

    rest = lines[3:]
    comments_idx = _find_heading(rest, _COMMENTS_HEADING)
    links_idx = _find_heading(rest, _LINKS_HEADING)

    if comments_idx == -1 or links_idx == -1 or comments_idx >= links_idx:
        raise ValueError("Invalid markdown card format: missing sections")

    body_lines = rest[:comments_idx]
    comments_lines = rest[comments_idx + 1:links_idx]
    links_lines = rest[links_idx + 1:]

    comments = _parse_comments(comments_lines)
    links = _parse_json_bullets(links_lines, Link)

    body = "\n".join(body_lines).rstrip("\n")

    return Card(
        id=meta["id"],
        title=meta["title"],
        body=body,
        owner_id=meta["owner_id"],
        created_at=meta["created_at"],
        updated_at=meta["updated_at"],
        comments=comments,
        links=links,
    )


def _find_heading(lines: list[str], heading: str) -> int:
    for idx, line in enumerate(lines):
        if line.strip() == heading:
            return idx
    return -1


# Pattern: <!-- comment id="..." card_id="..." author_id="..." created_at="..." -->
_COMMENT_META_RE = re.compile(
    r'<!--\s*comment\s+'
    r'id="(?P<id>[^"]+)"\s+'
    r'card_id="(?P<card_id>[^"]+)"\s+'
    r'author_id="(?P<author_id>[^"]+)"\s+'
    r'created_at="(?P<created_at>[^"]+)"\s*-->'
)


def _parse_comments(lines: list[str]) -> list[Comment]:
    """Parse comments from readable format (HTML comment meta + body line).
    Falls back to legacy JSON bullet format for backwards compatibility."""
    result = []
    text = "\n".join(lines)

    # New format: HTML comment blocks
    if "<!-- comment" in text:
        matches = list(_COMMENT_META_RE.finditer(text))
        for m in matches:
            # Body is the text after this match until the next match (or end)
            start = m.end()
            next_match = None
            for nm in matches:
                if nm.start() > m.start():
                    next_match = nm
                    break
            end = next_match.start() if next_match else len(text)
            body = text[start:end].strip()
            result.append(Comment(
                id=m.group("id"),
                card_id=m.group("card_id"),
                author_id=m.group("author_id"),
                body=body,
                created_at=m.group("created_at"),
            ))
        return result

    # Legacy format: JSON bullets
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped == "- (none)":
            continue
        if not stripped.startswith("- "):
            continue
        payload = stripped[2:].strip()
        if not payload:
            continue
        try:
            result.append(Comment(**json.loads(payload)))
        except Exception:
            continue
    return result


def _parse_json_bullets(lines: list[str], model_cls):
    result = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped == "- (none)":
            continue
        if not stripped.startswith("- "):
            continue
        payload = stripped[2:].strip()
        if not payload:
            continue
        result.append(model_cls(**json.loads(payload)))
    return result
