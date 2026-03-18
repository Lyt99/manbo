"""System router — status endpoint."""

from fastapi import APIRouter

from app.storage.users import read_users

router = APIRouter(tags=["system"])


@router.get("/system/status")
async def system_status():
    """Return whether first-time setup is required."""
    setup_required = len(read_users()) == 0
    return {"data": {"setup_required": setup_required}}
