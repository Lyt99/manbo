"""Pydantic models for Link (Connection) entity."""

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field
import uuid


class Link(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    card_a_id: str  # canonical endpoint A
    card_b_id: str  # canonical endpoint B
    creator_id: str
    direction: Literal["inbound", "outbound"] | None = None
    target_card_id: str | None = None
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    @property
    def unique_key(self) -> tuple[str, str]:
        return tuple(sorted((self.card_a_id, self.card_b_id)))


class LinkCreate(BaseModel):
    card_a_id: str
    card_b_id: str
