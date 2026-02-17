"""Format incoming Matrix events for the buffer API."""


def format_message(event: dict, room_id: str) -> str:
    """Build the formatted string: [msg:{event_id}] [chat:{room_id}] @{sender}: {text}"""
    event_id = event.get("event_id", "?")
    sender = event.get("sender", "@unknown")
    body = event.get("content", {}).get("body", "")

    return f"[msg:{event_id}] [chat:{room_id}] {sender}: {body}"
