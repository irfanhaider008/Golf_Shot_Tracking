"""Shared utility helpers."""

from datetime import datetime


def format_datetime_display(iso_string):
    """Format ISO datetime for display."""
    if not iso_string:
        return ""
    try:
        dt = datetime.fromisoformat(iso_string)
        return dt.strftime("%b %d, %Y %I:%M %p")
    except ValueError:
        return iso_string


def format_deviation(deviation):
    """Format left/right deviation for display."""
    if deviation is None:
        return "—"
    if deviation < 0:
        return f"{abs(deviation):.1f} yds left"
    if deviation > 0:
        return f"{deviation:.1f} yds right"
    return "On target"


def build_query_string(params, exclude=None):
    """Build URL query string from dict, excluding specified keys."""
    exclude = exclude or set()
    parts = []
    for key, value in params.items():
        if key in exclude or value is None or value == "":
            continue
        parts.append(f"{key}={value}")
    return "&".join(parts)
