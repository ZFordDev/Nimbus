"""Launch Nimbus or inspect a provider's raw forecast from the terminal."""

import argparse
import sys
from http.client import HTTPException
from urllib.error import HTTPError

from src.providers import open_meteo

# ZFordDev: use a public sample point in Brisbane for repeatable pulls.
_BRISBANE = (-27.47, 153.03)


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch Nimbus or pull a raw weather forecast.", allow_abbrev=False)
    parser.add_argument("--pp", choices=("open-meteo",), help="pull raw JSON from this provider")
    parser.add_argument("--lat", type=float, help="forecast latitude, used with --lon")
    parser.add_argument("--lon", type=float, help="forecast longitude, used with --lat")
    args, remaining = parser.parse_known_args()
    if args.pp is None:
        if args.lat is not None or args.lon is not None:
            parser.error("--lat and --lon require --pp")
        # ZFordDev: wait until we're launching the desktop before importing Qt.
        from src.app import main as launch_desktop

        return launch_desktop()

    if remaining:
        parser.error(f"unrecognized arguments: {' '.join(remaining)}")
    latitude, longitude = args.lat, args.lon
    if latitude is None and longitude is None:
        latitude, longitude = _BRISBANE
    elif latitude is None or longitude is None:
        parser.error("--lat and --lon must be supplied together")
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        parser.error("latitude must be between -90 and 90 and longitude between -180 and 180")

    try:
        payload = open_meteo.fetch_forecast(latitude, longitude)
    except HTTPError as error:
        print(f"Open-Meteo request failed (HTTP {error.code}).", file=sys.stderr)
        return 1
    except (OSError, HTTPException):
        print("Could not connect to Open-Meteo or finish reading its response.", file=sys.stderr)
        return 1
    except (ValueError, RecursionError):
        print("Open-Meteo returned an invalid forecast response.", file=sys.stderr)
        return 1

    # ZFordDev: keep stdout pipe-friendly and leave the provider's JSON exactly as it arrived.
    sys.stdout.buffer.write(payload)
    return 0
