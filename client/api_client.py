import requests
from datetime import datetime, timezone


API_BASE_URL = "http://localhost:8000/api"


def normalize_event(event):
    event = event.copy()
    timestamp = event.get("time")

    if isinstance(timestamp, (int, float)):
        event["time"] = datetime.fromtimestamp(
            timestamp / 1000,
            tz=timezone.utc,
        ).strftime("%Y-%m-%d %H:%M UTC")

    elif isinstance(timestamp, str):
        try:
            event["time"] = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            ).strftime("%Y-%m-%d %H:%M UTC")
        except ValueError:
            pass

    event["url"] = event.get("detail_url", "")

    if event.get("magnitude") is None:
        event["magnitude"] = 0.0

    if event.get("place") is None:
        event["place"] = "Unknown"

    return event


def get_events():
    response = requests.get(
        f"{API_BASE_URL}/events/",
        timeout=5,
    )

    response.raise_for_status()
    events = response.json().get("events", [])

    return [normalize_event(event) for event in events]


def get_live_earthquakes():
    response = requests.get(
        f"{API_BASE_URL}/earthquakes/live/",
        timeout=15,
    )

    response.raise_for_status()
    earthquakes = response.json().get("earthquakes", [])

    return [normalize_event(event) for event in earthquakes]