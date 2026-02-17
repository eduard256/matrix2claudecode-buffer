"""Matrix sync loop — long-poll /sync and dispatch events to handlers."""

import time

import httpx

import config
from logger import log


# Reusable HTTP client for Matrix API calls.
_client: httpx.Client | None = None


def _get_client() -> httpx.Client:
    """Lazy-init a persistent httpx client with auth headers."""
    global _client
    if _client is None:
        _client = httpx.Client(
            base_url=config.MATRIX_HOMESERVER,
            headers={"Authorization": f"Bearer {config.MATRIX_ACCESS_TOKEN}"},
            timeout=60.0,
        )
    return _client


def _initial_sync() -> str:
    """Perform initial sync with timeout=0 to get the since token.
    Skips all historical events so the bot only processes new messages."""
    log("SYNC", "initial sync to get since token...")
    r = _get_client().get("/_matrix/client/v3/sync", params={"timeout": "0"})
    r.raise_for_status()
    token = r.json()["next_batch"]
    log("SYNC", f"got since token: {token}")
    return token


def _sync(since: str) -> dict:
    """Long-poll /sync with a 30s timeout. Returns the full sync response."""
    # Filter to only get room timeline events — reduces traffic.
    sync_filter = (
        '{"room":{"timeline":{"limit":50},'
        '"state":{"lazy_load_members":true},'
        '"ephemeral":{"types":[]}},'
        '"presence":{"types":[]}}'
    )
    r = _get_client().get(
        "/_matrix/client/v3/sync",
        params={
            "since": since,
            "timeout": "30000",
            "filter": sync_filter,
        },
    )
    r.raise_for_status()
    return r.json()


def _extract_events(sync_response: dict) -> list[tuple[str, dict]]:
    """Extract (room_id, event) pairs from a sync response.
    Only returns events from the configured room."""
    events = []
    rooms = sync_response.get("rooms", {}).get("join", {})

    for room_id in config.MATRIX_ROOM_IDS:
        if room_id not in rooms:
            continue

        room_data = rooms[room_id]
        timeline = room_data.get("timeline", {}).get("events", [])

        for event in timeline:
            events.append((room_id, event))

    return events


# Retry delay on errors (seconds).
RETRY_DELAY = 5


def run_sync_loop(dispatch_fn) -> None:
    """Run the sync loop forever. Calls dispatch_fn(room_id, event) for each event.
    On any error, waits RETRY_DELAY seconds and retries."""
    since = _initial_sync()

    while True:
        try:
            data = _sync(since)
            since = data["next_batch"]

            for room_id, event in _extract_events(data):
                try:
                    dispatch_fn(room_id, event)
                except Exception as e:
                    log("ERROR", f"handler error: {e}")

        except Exception as e:
            log("ERROR", f"sync error: {e}, retrying in {RETRY_DELAY}s...")
            time.sleep(RETRY_DELAY)
