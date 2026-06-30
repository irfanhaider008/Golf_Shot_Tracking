"""Input sanitization helpers."""

import re

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_HTML_TAG = re.compile(r"<[^>]*>")


def _strip_control_chars(value: str) -> str:
    return _CONTROL_CHARS.sub("", value)


def sanitize_text(value, max_length: int = 500) -> str | None:
    """Strip control chars, HTML tags, and enforce max length."""
    if value is None:
        return None
    cleaned = _strip_control_chars(str(value).strip())
    cleaned = _HTML_TAG.sub("", cleaned)
    if not cleaned:
        return None
    return cleaned[:max_length]


def sanitize_notes(value, max_length: int = 500) -> str | None:
    return sanitize_text(value, max_length=max_length)


def sanitize_search_text(value, max_length: int = 100) -> str | None:
    """Sanitize search input; strip SQL LIKE wildcards."""
    cleaned = sanitize_text(value, max_length=max_length)
    if cleaned is None:
        return None
    return cleaned.replace("%", "").replace("_", "")
