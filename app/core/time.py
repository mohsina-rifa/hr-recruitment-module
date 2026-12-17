"""The app's only clock and its Dhaka calendar helpers.

Every time-dependent rule takes `now` as an argument; only `now_utc()` reads the
clock, so tests fix time by passing an instant instead of mocking datetime.
"""

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

DHAKA = ZoneInfo("Asia/Dhaka")
WEEKEND = frozenset({4, 5})  # Friday and Saturday, by date.weekday()


def now_utc() -> datetime:
    return datetime.now(UTC)


def to_dhaka(instant: datetime) -> datetime:
    if instant.tzinfo is None:
        # A naive time could be either zone; guessing would move deadlines by six hours.
        raise ValueError("to_dhaka needs a timezone-aware datetime")
    return instant.astimezone(DHAKA)


def dhaka_date(instant: datetime) -> date:
    return to_dhaka(instant).date()


def deadline_cutoff_utc(day: date) -> datetime:
    """The first instant after the Dhaka calendar day `day`: 18:00 UTC on that day."""
    next_midnight = datetime.combine(day + timedelta(days=1), time.min, tzinfo=DHAKA)
    return next_midnight.astimezone(UTC)


def touches_weekend(start: datetime, end: datetime) -> bool:
    """True when any part of the half-open range [start, end) is on a Dhaka Friday or Saturday."""
    if end <= start:
        raise ValueError("end must be after start")
    day = dhaka_date(start)
    # The range excludes `end` itself, so an interview ending at 00:00 Friday does not touch it.
    last_day = dhaka_date(end - timedelta(microseconds=1))
    while day <= last_day:
        if day.weekday() in WEEKEND:
            return True
        day += timedelta(days=1)
    return False
