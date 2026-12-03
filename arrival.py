"""Estimated arrival time calculation."""
from datetime import timedelta


def eta(start, duration_seconds):
    """Return the arrival datetime: start time plus the trip duration in seconds."""
    if duration_seconds < 0:
        raise ValueError("Duration cannot be negative.")
    return start + timedelta(seconds=duration_seconds)


def format_eta(start, duration_seconds):
    """Return the arrival time as readable text, e.g. '09:30 AM on Dec 01, 2026'."""
    return eta(start, duration_seconds).strftime("%I:%M %p on %b %d, %Y")