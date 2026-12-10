import pytest
import requests.exceptions

from django.test import Client
from unittest.mock import patch
from events.models import Event


@pytest.fixture
def api_client():
    return Client()


@pytest.fixture
def sample_event(db):
    return Event.objects.create(
        usgs_id="test001",
        magnitude=5.0,
        place="Test Place",
        time="2024-01-01T00:00:00Z",
        longitude=0.0,
        latitude=0.0,
        detail_url="https://example.com",
    )


@pytest.mark.django_db
def test_event_list_returns_all_events(api_client, sample_event):
    response = api_client.get("/api/events/")

    assert response.status_code == 200

    data = response.json()

    assert len(data["events"]) == 1
    assert data["events"][0]["id"] == "test001"
    assert data["events"][0]["magnitude"] == 5.0


@pytest.mark.django_db
def test_event_detail_returns_correct_event(api_client, sample_event):
    response = api_client.get("/api/events/test001/")

    assert response.status_code == 200

    data = response.json()

    assert data["event"]["id"] == "test001"
    assert data["event"]["magnitude"] == 5.0
    assert data["event"]["place"] == "Test Place"


@pytest.mark.django_db
def test_event_detail_returns_404(api_client):
    response = api_client.get("/api/events/nonexistent/")

    assert response.status_code == 404
    assert response.json()["error"] == "Event not found"


@pytest.mark.django_db
@patch("events.views.fetch_live_earthquakes")
def test_live_returns_data(mock_fetch, api_client):
    mock_fetch.return_value = [
        {
            "id": "test",
            "magnitude": 5.0,
            "place": "Test",
        }
    ]

    response = api_client.get("/api/earthquakes/live/")

    assert response.status_code == 200
    assert len(response.json()["earthquakes"]) == 1
    assert response.json()["earthquakes"][0]["id"] == "test"

    mock_fetch.assert_called_once()


@pytest.mark.django_db
@patch("events.views.fetch_live_earthquakes")
def test_live_returns_503_on_timeout(mock_fetch, api_client):
    mock_fetch.side_effect = requests.exceptions.Timeout()

    response = api_client.get("/api/earthquakes/live/")

    assert response.status_code == 503
    assert "error" in response.json()


@pytest.mark.django_db
@patch("events.views.fetch_live_earthquakes")
def test_live_returns_503_on_connection_error(mock_fetch, api_client):
    mock_fetch.side_effect = requests.exceptions.ConnectionError()

    response = api_client.get("/api/earthquakes/live/")

    assert response.status_code == 503
    assert "error" in response.json()


@pytest.mark.django_db
@patch("events.views.fetch_live_earthquakes")
def test_live_returns_503_on_http_error(mock_fetch, api_client):
    mock_fetch.side_effect = requests.exceptions.HTTPError(
        "500 Server Error"
    )

    response = api_client.get("/api/earthquakes/live/")

    assert response.status_code == 503
    assert "error" in response.json()