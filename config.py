"""Configuration loaded from environment variables."""

import os
import sys


MATRIX_HOMESERVER: str = os.environ.get("MATRIX_HOMESERVER", "")
MATRIX_ACCESS_TOKEN: str = os.environ.get("MATRIX_ACCESS_TOKEN", "")
MATRIX_BOT_USER_ID: str = os.environ.get("MATRIX_BOT_USER_ID", "")
MATRIX_ROOM_IDS: set[str] = set(
    r.strip() for r in os.environ.get("MATRIX_ROOM_IDS", "").split(",") if r.strip()
)
BUFFER_URL: str = os.environ.get("BUFFER_URL", "http://localhost:3856")
BUFFER_USER: str = os.environ.get("BUFFER_USER", "")
BUFFER_PASS: str = os.environ.get("BUFFER_PASS", "")


def validate() -> None:
    """Exit immediately if required env vars are missing."""
    missing = []
    if not MATRIX_HOMESERVER:
        missing.append("MATRIX_HOMESERVER")
    if not MATRIX_ACCESS_TOKEN:
        missing.append("MATRIX_ACCESS_TOKEN")
    if not MATRIX_BOT_USER_ID:
        missing.append("MATRIX_BOT_USER_ID")
    if not MATRIX_ROOM_IDS:
        missing.append("MATRIX_ROOM_IDS")
    if not BUFFER_USER:
        missing.append("BUFFER_USER")
    if not BUFFER_PASS:
        missing.append("BUFFER_PASS")
    if missing:
        print(f"FATAL: missing env vars: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)
