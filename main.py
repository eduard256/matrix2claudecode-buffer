"""Entry point — start the Matrix bot with sync polling."""

import config
from handlers import on_text, on_clear, on_non_text
from logger import log
from matrix_client import run_sync_loop


# Text message types that we forward to the buffer.
_TEXT_TYPES = {"m.text", "m.notice"}

# Non-text message types that we log and ignore.
_NON_TEXT_TYPES = {"m.image", "m.file", "m.video", "m.audio", "m.location", "m.emote"}


def dispatch(room_id: str, event: dict) -> None:
    """Route a Matrix event to the appropriate handler."""
    # Only process m.room.message events.
    if event.get("type") != "m.room.message":
        return

    # Ignore own messages.
    sender = event.get("sender", "")
    if sender == config.MATRIX_BOT_USER_ID:
        return

    content = event.get("content", {})
    msgtype = content.get("msgtype", "")
    body = content.get("body", "")

    # Check for /clear command.
    if msgtype in _TEXT_TYPES and body.strip() == "/clear":
        on_clear(event, room_id)
        return

    # Regular text message.
    if msgtype in _TEXT_TYPES:
        on_text(event, room_id)
        return

    # Non-text (image, file, etc.).
    if msgtype in _NON_TEXT_TYPES:
        on_non_text(event, room_id)
        return


def main() -> None:
    config.validate()
    log("STARTUP", f"bot starting, syncing with {config.MATRIX_HOMESERVER}...")
    run_sync_loop(dispatch)


if __name__ == "__main__":
    main()
