import requests
from datetime import datetime, timedelta, timezone


USGS_BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def fetch_live_earthquakes(min_magnitude=None, limit=None, period="day"):
    params = {"format": "geojson"}

    periods = {
        "hour": 1,
        "day": 24,
        "week": 168,
        "month": 720,
    }

    hours = periods.get(period, 24)
    start = datetime.now(timezone.utc) - timedelta(hours=hours)
    params["starttime"] = start.strftime("%Y-%m-%dT%H:%M:%S")

    if min_magnitude is not None:
        params["minmagnitude"] = min_magnitude

    if limit is not None:
        params["limit"] = limit

    response = requests.get(
        USGS_BASE_URL,
        params=params,
        timeout=10,
    )

    response.raise_for_status()
    data = response.json()

    results = []

    for feature in data.get("features", []):
        props = feature.get("properties", {})
        coords = feature.get("geometry", {}).get("coordinates", [0, 0])

        results.append({
            "id": feature.get("id", ""),
            "magnitude": props.get("mag", 0.0),
            "place": props.get("place", "Unknown"),
            "time": props.get("time", 0),
            "longitude": coords[0],
            "latitude": coords[1],
            "detail_url": props.get("url", ""),
            "felt": props.get("felt") or 0,
            "tsunami": props.get("tsunami", 0),
            "alert": props.get("alert") or "",
        })

    return results