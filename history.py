"""Trip history log: saves completed trips to a JSON file and reads them back."""
import json
from datetime import datetime

DEFAULT_FILE = "history.json"


def load_trips(path=DEFAULT_FILE):
    """Return the list of saved trips. A missing or damaged file gives an empty list."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_trip(path, trip):
    """Append one trip (a dict) to the file. Adds a saved_at timestamp if missing."""
    trips = load_trips(path)
    trip = dict(trip)
    trip.setdefault("saved_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
    trips.append(trip)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(trips, f, indent=2)
    return trip


def format_history(trips):
    """Return printable text for a list of trips."""
    if not trips:
        return "No trips saved yet."
    lines = []
    for number, t in enumerate(trips, 1):
        lines.append(
            f"{number}. {t.get('saved_at', '?')} | {t.get('vehicle', '?')} | "
            f"{t.get('start', '?')} -> {t.get('end', '?')} | "
            f"{t.get('distance_km', '?')} km | {t.get('duration', '?')}"
        )
    return "\n".join(lines)
