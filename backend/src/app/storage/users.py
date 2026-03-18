"""User file read/write operations."""

import json
import os
from pathlib import Path

from app.config import USERS_FILE
from app.models.user import User


def _atomic_write(path: Path, data: str) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, path)


def read_users() -> list[User]:
    if not USERS_FILE.exists():
        return []
    raw = USERS_FILE.read_text(encoding="utf-8")
    return [User(**u) for u in json.loads(raw)]


def write_users(users: list[User]) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write(USERS_FILE, json.dumps([u.model_dump() for u in users], ensure_ascii=False))


def find_user(user_id: str) -> User | None:
    return next((u for u in read_users() if u.id == user_id), None)


def find_user_by_username(username: str) -> User | None:
    return next((u for u in read_users() if u.username == username), None)
