"""Matrix event handlers."""

import buffer_client
from formatter import format_message
from logger import log


def on_text(event: dict, room_id: str) -> None:
    """Handle incoming text messages — format and send to buffer."""
    formatted = format_message(event, room_id)
    log("MESSAGE", formatted)
    buffer_client.send(formatted)


def on_clear(event: dict, room_id: str) -> None:
    """Handle /clear command — reset Claude session."""
    sender = event.get("sender", "@unknown")
    log("COMMAND", f"/clear from {sender} in room {room_id}")

    if buffer_client.clear_session():
        log("SESSION", "cleared successfully")
    else:
        log("SESSION", "failed to clear")


def on_non_text(event: dict, room_id: str) -> None:
    """Log and ignore non-text messages (images, files, video, audio, etc.)."""
    sender = event.get("sender", "@unknown")
    msgtype = event.get("content", {}).get("msgtype", "unknown")
    log("IGNORED", f"{msgtype} message from {sender} in room {room_id}")
