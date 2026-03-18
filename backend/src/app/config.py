"""Application configuration — data directory paths."""

import os
from pathlib import Path

# Base data directory (relative to the backend/ root by default)
_BASE = Path(__file__).resolve().parent.parent.parent.parent  # backend/
DATA_DIR = Path(os.environ.get("DATA_DIR", str(_BASE / "data")))

USERS_FILE = DATA_DIR / "users.json"
SESSIONS_FILE = DATA_DIR / "sessions.json"
CARDS_DIR = DATA_DIR / "cards"

CARD_EXTENSION = ".md"
MAX_COMMENTS_PER_CARD = 50

