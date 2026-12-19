"""Dhaka time core (BR1.9, BR1.10).

Dhaka is UTC+6 all year, with no daylight saving. The fixed offset is deliberate:
the Dhaka calendar day runs from 00:00 to the next 00:00 Dhaka time.
"""

from datetime import UTC, datetime, timedelta, timezone

DHAKA_OFFSET = timedelta(hours=6)
DHAKA_TZ = timezone(DHAKA_OFFSET, name="Asia/Dhaka")


def dhaka_now() -> datetime:
    """Current time in Dhaka: the UTC instant shifted to UTC+6."""
    return datetime.now(UTC).astimezone(DHAKA_TZ)


def normalize_minute(moment: datetime) -> datetime:
    """Return the moment in Dhaka time with seconds and microseconds set to zero.

    Times are compared to the minute (SRS 3.9), so 10:30:45 counts as 10:30.
    A naive datetime is refused: an unlabelled time could be read in the wrong zone.
    """
    if moment.tzinfo is None:
        raise ValueError("normalize_minute needs a timezone-aware datetime.")
    return moment.astimezone(DHAKA_TZ).replace(second=0, microsecond=0)
