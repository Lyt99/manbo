"""Markdown serialization and parsing for card documents."""

from __future__ import annotations

import json
import re

from app.models.card import Card
from app.models.comment import Comment
from app.models.link import Link


_META_START = "---"
_COMMENTS_HEADING = "## Comments"
_LINKS_HEADING = "## Links"


def _render_link(l: Link) -> str:
    """Render a link as: HTML comment (metadata) + readable direction line."""
    attrs = (
        f'id="{l.id}" '
        f'card_a_id="{l.card_a_id}" '
        f'card_b_id="{l.card_b_id}" '
        f'creator_id="{l.creator_id}" '
        f'created_at="{l.created_at}"'
    )
    direction_line = f"{l.direction} → {l.target_card_id}"
    return f"<!-- link {attrs} -->\n{direction_line}"


def _render_comment(c: Comment) -> str:
    """Render a comment as: HTML comment (metadata) + author header line + body."""
    attrs = (
        f'id="{c.id}" '
        f'card_id="{c.card_id}" '
        f'author_id="{c.author_id}" '
        f'author_name="{c.author_name}" '
        f'created_at="{c.created_at}"'
    )
    date_display = c.created_at[:16].replace("T", " ")
    header = f"**{c.author_name}** · {date_display}"
    return f"<!-- comment {attrs} -->\n{header}\n{c.body}"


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
    sorted_links = sorted(card.links, key=lambda x: x.created_at)
    link_blocks = [_render_link(l) for l in sorted_links]

    comments_block = "\n\n".join(comment_blocks) if comment_blocks else "- (none)"
    links_block = "\n\n".join(link_blocks) if link_blocks else "- (none)"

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
    links = _parse_links(links_lines)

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


# Pattern: <!-- comment id="..." card_id="..." author_id="..." author_name="..." created_at="..." -->
_COMMENT_META_RE = re.compile(
    r'<!--\s*comment\s+'
    r'id="(?P<id>[^"]+)"\s+'
    r'card_id="(?P<card_id>[^"]+)"\s+'
    r'author_id="(?P<author_id>[^"]+)"\s+'
    r'(?:author_name="(?P<author_name>[^"]*)"\s+)?'
    r'created_at="(?P<created_at>[^"]+)"\s*-->'
)

# Header line pattern: **Name** · YYYY-MM-DD HH:MM
_COMMENT_HEADER_RE = re.compile(r'^\*\*[^*]+\*\* · \d{4}-\d{2}-\d{2} \d{2}:\d{2}\s*$')


def _parse_comments(lines: list[str]) -> list[Comment]:
    result = []
    text = "\n".join(lines)
    matches = list(_COMMENT_META_RE.finditer(text))
    for m in matches:
        start = m.end()
        next_match = None
        for nm in matches:
            if nm.start() > m.start():
                next_match = nm
                break
        end = next_match.start() if next_match else len(text)
        raw_body = text[start:end].strip()
        # Strip the display header line (**Name** · date)
        body_lines = raw_body.splitlines()
        if body_lines and _COMMENT_HEADER_RE.match(body_lines[0]):
            body_lines = body_lines[1:]
        body = "\n".join(body_lines).strip()
        result.append(Comment(
            id=m.group("id"),
            card_id=m.group("card_id"),
            author_id=m.group("author_id"),
            author_name=m.group("author_name") or "",
            body=body,
            created_at=m.group("created_at"),
        ))
    return result


_LINK_META_RE = re.compile(
    r'<!--\s*link\s+'
    r'id="(?P<id>[^"]+)"\s+'
    r'card_a_id="(?P<card_a_id>[^"]+)"\s+'
    r'card_b_id="(?P<card_b_id>[^"]+)"\s+'
    r'creator_id="(?P<creator_id>[^"]+)"\s+'
    r'created_at="(?P<created_at>[^"]+)"\s*-->'
)


def _parse_links(lines: list[str]) -> list[Link]:
    text = "\n".join(lines)
    result = []
    for m in _LINK_META_RE.finditer(text):
        # Extract direction line immediately following the tag
        rest = text[m.end():].lstrip("\n")
        direction_line = rest.splitlines()[0] if rest.splitlines() else ""
        direction: str | None = None
        target_card_id: str | None = None
        dm = re.match(r'^(inbound|outbound)\s*→\s*(\S+)', direction_line)
        if dm:
            direction = dm.group(1)
            target_card_id = dm.group(2)
        result.append(Link(
            id=m.group("id"),
            card_a_id=m.group("card_a_id"),
            card_b_id=m.group("card_b_id"),
            creator_id=m.group("creator_id"),
            created_at=m.group("created_at"),
            direction=direction,
            target_card_id=target_card_id,
        ))
    return result
