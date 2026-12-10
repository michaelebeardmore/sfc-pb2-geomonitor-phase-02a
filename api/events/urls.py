from django.urls import path
from . import views


urlpatterns = [
    path("events/", views.event_list, name="event_list"),

    path(
        "events/<str:usgs_id>/",
        views.event_detail,
        name="event_detail",
    ),

    path(
        "earthquakes/live/",
        views.earthquakes_live,
        name="earthquakes_live",
    ),
]