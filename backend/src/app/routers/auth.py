"""Auth router — setup, login, logout, me endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.auth.password import hash_password, verify_password
from app.dependencies import get_current_user
from app.models.user import User, UserCreateWithPassword, UserPublic
from app.storage.sessions import create_session
from app.storage.users import find_user_by_username, read_users, write_users

router = APIRouter(tags=["auth"])

_SESSION_COOKIE = "session"
_SESSION_MAX_AGE = 8 * 3600  # 8 hours in seconds


def _user_to_public(user: User) -> dict:
    return UserPublic(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_admin=user.is_admin,
        created_at=user.created_at,
    ).model_dump()


@router.post("/auth/setup", status_code=status.HTTP_201_CREATED)
async def setup_admin(body: UserCreateWithPassword):
    """Create the first administrator account (first-time setup only)."""
    users = read_users()
    if users:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "SETUP_ALREADY_DONE", "message": "Setup has already been completed"},
        )
    new_user = User(
        username=body.username,
        display_name=body.username,
        is_admin=True,
        password_hash=hash_password(body.password),
    )
    write_users([new_user])
    return {"data": _user_to_public(new_user)}


@router.post("/auth/login")
async def login(body: dict, response: Response):
    """Authenticate with username/password and set a session cookie."""
    username = body.get("username", "").strip()
    password = body.get("password", "")

    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "VALIDATION_ERROR", "message": "Username and password are required"},
        )

    users = read_users()
    if not users:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "SETUP_REQUIRED", "message": "First-time setup not completed"},
        )

    user = find_user_by_username(username)
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_CREDENTIALS", "message": "Invalid username or password"},
        )

    session = create_session(user.id)
    response.set_cookie(
        key=_SESSION_COOKIE,
        value=session.token,
        httponly=True,
        samesite="lax",
        path="/",
        max_age=_SESSION_MAX_AGE,
    )
    return {"data": _user_to_public(user)}


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, current_user: User = Depends(get_current_user)):
    """Terminate all sessions for the current user."""
    from app.storage.sessions import delete_sessions_for_user
    delete_sessions_for_user(current_user.id)
    response.delete_cookie(key=_SESSION_COOKIE, path="/")


@router.get("/auth/me")
async def me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user."""
    return {"data": _user_to_public(current_user)}
