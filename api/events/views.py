import requests.exceptions

from django.http import JsonResponse
from .models import Event
from .usgs_service import fetch_live_earthquakes


def event_to_dict(event):
    return {
        "id": event.usgs_id,
        "magnitude": event.magnitude,
        "place": event.place,
        "time": event.time,
        "longitude": event.longitude,
        "latitude": event.latitude,
        "detail_url": event.detail_url,
        "felt": event.felt,
        "tsunami": event.tsunami,
        "alert": event.alert,
    }


def event_list(request):
    events = Event.objects.all()

    results = []

    for event in events:
        results.append(event_to_dict(event))

    return JsonResponse({"events": results})


def event_detail(request, usgs_id):
    try:
        event = Event.objects.get(usgs_id=usgs_id)

    except Event.DoesNotExist:
        return JsonResponse(
            {"error": "Event not found"},
            status=404,
        )

    return JsonResponse({"event": event_to_dict(event)})


def earthquakes_live(request):
    try:
        earthquakes = fetch_live_earthquakes()

    except requests.exceptions.Timeout:
        return JsonResponse(
            {"error": "USGS API timed out. Try again shortly."},
            status=503,
        )

    except requests.exceptions.ConnectionError:
        return JsonResponse(
            {"error": "Could not connect to the USGS API."},
            status=503,
        )

    except requests.exceptions.HTTPError as e:
        return JsonResponse(
            {"error": f"USGS API error: {e}"},
            status=503,
        )

    return JsonResponse({"earthquakes": earthquakes})