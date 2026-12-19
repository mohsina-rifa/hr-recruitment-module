"""Follow-up rules on plain values: no database, no network (BR3.2, BR3.3, BR3.7, BR3.8).

Each function returns an error message, or None when the value is fine. The service turns
the messages into one 422 that names every bad field.
"""

import re
from datetime import date, time

from domain_shared.time_core import normalize_minute
from followups.models import NOTE_MAX_LENGTH, FollowUpKind

REQUIRED_MESSAGE = "This field is required."
TEXT_MAX_LENGTH = NOTE_MAX_LENGTH


def kind_error(value) -> str | None:
    if value is None:
        return REQUIRED_MESSAGE
    if value not in FollowUpKind.values:
        return "Choose a call or a meeting."
    return None


DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_PATTERN = re.compile(r"^\d{2}:\d{2}(:\d{2})?$")


def date_error(value) -> str | None:
    """The Dhaka calendar date, sent as YYYY-MM-DD (contract FollowUpIn)."""
    if value is None:
        return REQUIRED_MESSAGE
    if not isinstance(value, str) or not DATE_PATTERN.match(value):
        return "Enter a date as YYYY-MM-DD."
    try:
        date.fromisoformat(value)
    except ValueError:
        return "Enter a date as YYYY-MM-DD."
    return None


def time_error(value) -> str | None:
    """The Dhaka start time, sent as HH:MM or HH:MM:SS. Seconds are dropped later."""
    if value is None:
        return REQUIRED_MESSAGE
    if not isinstance(value, str) or not TIME_PATTERN.match(value):
        return "Enter a time as HH:MM."
    try:
        time.fromisoformat(value)
    except ValueError:
        return "Enter a time as HH:MM."
    return None


def note_error(value) -> str | None:
    return _text_error(value, "Enter a note.")


def outcome_error(value) -> str | None:
    return _text_error(value, "Enter an outcome.")


def reason_error(value) -> str | None:
    return _text_error(value, "Enter a reason.")


def _text_error(value, blank_message: str) -> str | None:
    if value is None:
        return REQUIRED_MESSAGE
    if not isinstance(value, str):
        return "Must be text."
    if not value.strip():
        return blank_message
    if len(value) > TEXT_MAX_LENGTH:
        return f"Must be at most {TEXT_MAX_LENGTH} characters."
    return None


def is_past_minute(scheduled_utc, now_utc) -> bool:
    """True when the scheduled Dhaka minute is at or before the current Dhaka minute (BR3.3).

    Both values are compared at the whole minute, so seconds never decide the answer.
    """
    return normalize_minute(scheduled_utc) <= normalize_minute(now_utc)
