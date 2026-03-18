"""Session file read/write operations."""

import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.config import SESSIONS_FILE
from app.models.session import Session

_SESSION_TTL_HOURS = 8


def _atomic_write(path: Path, data: str) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, path)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def read_sessions() -> list[Session]:
    if not SESSIONS_FILE.exists():
        return []
    raw = SESSIONS_FILE.read_text(encoding="utf-8")
    return [Session(**s) for s in json.loads(raw)]


def write_sessions(sessions: list[Session]) -> None:
    SESSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write(SESSIONS_FILE, json.dumps([s.model_dump() for s in sessions], ensure_ascii=False))


def create_session(user_id: str) -> Session:
    now = _now()
    session = Session(
        token=str(uuid.uuid4()),
        user_id=user_id,
        created_at=now.isoformat(),
        expires_at=(now + timedelta(hours=_SESSION_TTL_HOURS)).isoformat(),
    )
    sessions = read_sessions()
    sessions.append(session)
    write_sessions(sessions)
    return session


def find_session(token: str) -> Session | None:
    now = _now()
    for s in read_sessions():
        if s.token == token:
            expires = datetime.fromisoformat(s.expires_at)
            if expires > now:
                return s
    return None


def delete_session(token: str) -> None:
    sessions = [s for s in read_sessions() if s.token != token]
    write_sessions(sessions)


def delete_sessions_for_user(user_id: str) -> None:
    sessions = [s for s in read_sessions() if s.user_id != user_id]
    write_sessions(sessions)
