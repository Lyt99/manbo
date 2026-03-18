"""FastAPI dependencies — authentication via session cookie."""

from fastapi import Cookie, HTTPException, Request, status

from app.models.user import User
from app.storage.sessions import find_session
from app.storage.users import find_user, read_users

_SETUP_EXEMPT_PATHS = {"/api/auth/setup", "/api/system/status"}


async def require_setup_complete(request: Request) -> None:
    """Raise 403 SETUP_REQUIRED if no users exist and the route is not exempt."""
    if request.url.path not in _SETUP_EXEMPT_PATHS:
        if len(read_users()) == 0:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": "SETUP_REQUIRED", "message": "First-time setup not completed"},
            )


async def get_current_user(session: str | None = Cookie(default=None)) -> User:
    """Validate session cookie and return the corresponding User."""
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "Not authenticated"},
        )
    sess = find_session(session)
    if sess is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "Session expired or invalid"},
        )
    user = find_user(sess.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "User not found"},
        )
    return user
