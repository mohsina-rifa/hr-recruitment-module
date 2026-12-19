"""Dhaka time core (BR1.9, BR1.10).

Dhaka is UTC+6 all year, with no daylight saving. The fixed offset is deliberate:
the Dhaka calendar day runs from 00:00 to the next 00:00 Dhaka time.
"""

from datetime import UTC, date, datetime, time, timedelta, timezone

DHAKA_OFFSET = timedelta(hours=6)
DHAKA_TZ = timezone(DHAKA_OFFSET, name="Asia/Dhaka")


def dhaka_now() -> datetime:
    """Current time in Dhaka: the UTC instant shifted to UTC+6."""
    return datetime.now(UTC).astimezone(DHAKA_TZ)


def dhaka_date_of(moment: datetime) -> date:
    """Dhaka calendar date of a timezone-aware instant (the UTC date plus six hours)."""
    return normalize_minute(moment).date()


def dhaka_wall_clock(moment: datetime) -> str:
    """Dhaka date and minute as text, for responses: YYYY-MM-DD HH:MM."""
    return normalize_minute(moment).strftime("%Y-%m-%d %H:%M")


def dhaka_to_utc_minute(day: date, start: time) -> datetime:
    """A Dhaka date and start time as a UTC instant at the whole minute (seconds dropped)."""
    local = datetime.combine(day, start.replace(second=0, microsecond=0), tzinfo=DHAKA_TZ)
    return local.astimezone(UTC)


def normalize_minute(moment: datetime) -> datetime:
    """Return the moment in Dhaka time with seconds and microseconds set to zero.

    Times are compared to the minute (SRS 3.9), so 10:30:45 counts as 10:30.
    A naive datetime is refused: an unlabelled time could be read in the wrong zone.
    """
    if moment.tzinfo is None:
        raise ValueError("normalize_minute needs a timezone-aware datetime.")
    return moment.astimezone(DHAKA_TZ).replace(second=0, microsecond=0)
