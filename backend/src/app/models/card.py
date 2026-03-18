"""Pydantic models for Card (Zettel) entity."""

from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field
import uuid

from app.models.comment import Comment
from app.models.link import Link


class Card(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    body: str = ""
    owner_id: str
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    updated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    comments: list[Comment] = Field(default_factory=list)
    links: list[Link] = Field(default_factory=list)


class CardCreate(BaseModel):
    title: str
    body: str = ""


class CardUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
