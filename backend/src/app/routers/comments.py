"""Comments router — POST/DELETE /api/cards/{card_id}/comments."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import MAX_COMMENTS_PER_CARD
from app.dependencies import get_current_user
from app.models.comment import Comment, CommentCreate
from app.models.user import User
from app.storage.cards import read_card
from app.storage.comments import read_comments, write_comments
from app.storage.users import find_user

router = APIRouter(tags=["comments"])


@router.post("/cards/{card_id}/comments", status_code=status.HTTP_201_CREATED)
async def add_comment(
    card_id: str,
    body: CommentCreate,
    current_user: User = Depends(get_current_user),
):
    if not read_card(card_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Card not found"},
        )
    if not body.body.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "UNPROCESSABLE", "message": "Comment body cannot be empty"},
        )
    author = find_user(current_user.id)
    author_display_name = author.display_name if author else "Unknown"
    comment = Comment(
        card_id=card_id,
        author_id=current_user.id,
        author_name=author_display_name,
        body=body.body,
    )
    comments = read_comments(card_id)
    if len(comments) >= MAX_COMMENTS_PER_CARD:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "UNPROCESSABLE",
                "message": f"Comment limit reached ({MAX_COMMENTS_PER_CARD})",
            },
        )
    comments.append(comment)
    write_comments(card_id, comments)
    return {
        "data": {
            **comment.model_dump(),
            "author_display_name": author_display_name,
        }
    }


@router.delete("/cards/{card_id}/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    card_id: str,
    comment_id: str,
    current_user: User = Depends(get_current_user),
):
    comments = read_comments(card_id)
    comment = next((c for c in comments if c.id == comment_id), None)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "NOT_FOUND", "message": "Comment not found"},
        )
    if comment.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only the comment author can delete this comment"},
        )
    write_comments(card_id, [c for c in comments if c.id != comment_id])
