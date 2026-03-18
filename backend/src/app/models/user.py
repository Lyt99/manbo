"""Pydantic models for User entity."""

import re
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field, model_validator
import uuid


class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    display_name: str
    is_admin: bool = False
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    password_hash: str = ""


class UserPublic(BaseModel):
    """User representation safe to return in API responses (no password_hash)."""
    id: str
    username: str
    display_name: str
    is_admin: bool
    created_at: str


class UserCreate(BaseModel):
    username: str
    display_name: str
    is_admin: bool = False


_USERNAME_RE = re.compile(r'^[a-zA-Z0-9_]{3,32}$')
_HAS_LETTER = re.compile(r'[a-zA-Z]')
_HAS_DIGIT = re.compile(r'[0-9]')


class UserCreateWithPassword(BaseModel):
    """Used for admin setup — includes password fields with validation."""
    username: str
    password: str
    password_confirm: str

    @model_validator(mode='after')
    def validate_fields(self) -> 'UserCreateWithPassword':
        if not _USERNAME_RE.match(self.username):
            raise ValueError(
                'Username must be 3–32 characters and contain only letters, digits, or underscores'
            )
        if len(self.password) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not _HAS_LETTER.search(self.password):
            raise ValueError('Password must contain at least one letter')
        if not _HAS_DIGIT.search(self.password):
            raise ValueError('Password must contain at least one digit')
        if self.password != self.password_confirm:
            raise ValueError('Passwords do not match')
        return self
