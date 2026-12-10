"""GeoMonitor CLI — Phase II entry point."""

import sys
import requests.exceptions

from api_client import get_events, get_live_earthquakes

from earthquake import (
    filter_by_magnitude,
    filter_by_keyword,
    filter_by_time,
    sort_earthquakes,
)

from display import (
    format_significant_earthquake,
    display_earthquakes,
    display_summary,
)


def parse_args(args):
    """Parse command-line arguments."""

    options = {
        "time_period": "day",
        "min_magnitude": None,
        "keyword": None,
        "hours": None,
        "sort_by": "magnitude",
        "significant": False,
    }

    value_flags = {
        "--magnitude": ("min_magnitude", float),
        "--keyword": ("keyword", str),
        "--hours": ("hours", int),
        "--period": ("time_period", str),
        "--sort": ("sort_by", str),
    }

    i = 0

    while i < len(args):
        flag = args[i]

        if flag in value_flags and i + 1 < len(args):
            key, convert = value_flags[flag]
            options[key] = convert(args[i + 1])
            i += 2

        elif flag == "--significant":
            options["significant"] = True

            if options["min_magnitude"] is None:
                options["min_magnitude"] = 4.5

            i += 1

        else:
            i += 1

    return options


def run(args=None):
    """Fetch, filter, sort, and display earthquake data."""

    if args is None:
        args = sys.argv[1:]

    args = list(args)

    live_mode = bool(args and args[0] == "live")

    if live_mode:
        args = args[1:]

    options = parse_args(args)

    print("GeoMonitor — Earthquake Tracker")
    print("=" * 40)

    # Retrieve earthquake data from Django.
    try:
        if live_mode:
            print("Source: Live USGS data")
            quakes = get_live_earthquakes()

        else:
            print("Source: GeoMonitor database")
            quakes = get_events()

    except requests.exceptions.Timeout:
        print("\nThe GeoMonitor API timed out.")
        return

    except requests.exceptions.ConnectionError:
        print("\nCould not connect to the GeoMonitor API.")
        print("Make sure the Django server is running.")
        return

    except requests.exceptions.HTTPError as e:
        print(f"\nThe GeoMonitor API returned an error: {e}")
        return

    # Filter by minimum magnitude.
    if options["min_magnitude"] is not None:
        quakes = filter_by_magnitude(
            quakes,
            options["min_magnitude"],
        )

    # Filter by location keyword.
    if options["keyword"]:
        quakes = filter_by_keyword(
            quakes,
            options["keyword"],
        )

    # Filter by time.
    if options["hours"]:
        quakes = filter_by_time(
            quakes,
            options["hours"],
        )

    # Filter significant earthquakes.
    if options["significant"]:
        quakes = filter_by_magnitude(quakes, 4.5)

    # Sort earthquake records.
    quakes = sort_earthquakes(
        quakes,
        key=options["sort_by"],
        reverse=True,
    )

    # Display earthquake records.
    if options["significant"]:
        display_earthquakes(
            quakes,
            formatter=format_significant_earthquake,
        )

    else:
        display_earthquakes(quakes)

    # Display summary statistics.
    display_summary(quakes)


if __name__ == "__main__":
    run()
