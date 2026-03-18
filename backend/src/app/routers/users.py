"""Users router — GET/POST/DELETE /api/users."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models.user import User, UserCreate, UserPublic
from app.storage.users import find_user_by_username, read_users, write_users

router = APIRouter(tags=["users"])


def _public(user: User) -> dict:
    return UserPublic(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_admin=user.is_admin,
        created_at=user.created_at,
    ).model_dump()


@router.get("/users")
async def list_users():
    return {"data": [_public(u) for u in read_users()]}


@router.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(
    body: UserCreate,
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only admins can create users"},
        )
    if find_user_by_username(body.username):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "CONFLICT", "message": "Username already taken"},
        )
    new_user = User(username=body.username, display_name=body.display_name, is_admin=body.is_admin)
    users = read_users()
    users.append(new_user)
    write_users(users)
    return {"data": _public(new_user)}


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only admins can delete users"},
        )
    users = read_users()
    filtered = [u for u in users if u.id != user_id]
    if len(filtered) == len(users):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "User not found"},
        )
    write_users(filtered)
