"""Pydantic model for Session entity."""

from pydantic import BaseModel


class Session(BaseModel):
    token: str
    user_id: str
    created_at: str
    expires_at: str
