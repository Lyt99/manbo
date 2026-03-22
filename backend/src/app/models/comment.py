"""Pydantic models for Comment entity."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field
import uuid


class Comment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    card_id: str
    author_id: str
    author_name: str = ""
    body: str
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class CommentCreate(BaseModel):
    body: str


class CommentDeleteResult(BaseModel):
    removed: bool
