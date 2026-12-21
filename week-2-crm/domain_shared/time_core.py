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


def dhaka_today() -> date:
    """The current Dhaka calendar date, read on every call so a refresh uses the new day (BR4.3)."""
    return dhaka_now().date()


def dhaka_day_bounds(day: date) -> tuple[datetime, datetime]:
    """The UTC range [start, end) of one Dhaka calendar day (BR4.2).

    Dhaka day D runs from D 00:00 Dhaka time, which is D-1 18:00 UTC, up to D+1 00:00 Dhaka
    time, which is D 18:00 UTC. The database filters on this range, so no row is shifted.
    """
    start = dhaka_to_utc_minute(day, time(0, 0))
    end = dhaka_to_utc_minute(day + timedelta(days=1), time(0, 0))
    return start, end


def week_window(today: date) -> tuple[datetime, datetime]:
    """The UTC range [start, end) of the Dhaka week that holds `today` (BR5.4).

    The week starts at the most recent Sunday 00:00 Dhaka and ends at the following Sunday
    00:00 Dhaka. Every day counts, including Saturday. Python's weekday() gives Monday as 0
    and Sunday as 6, so the offset to the last Sunday is (weekday + 1) modulo 7.
    """
    days_since_sunday = (today.weekday() + 1) % 7
    start_day = today - timedelta(days=days_since_sunday)
    end_day = start_day + timedelta(days=7)
    return dhaka_to_utc_minute(start_day, time(0, 0)), dhaka_to_utc_minute(end_day, time(0, 0))


def dhaka_label(moment: datetime) -> str:
    """A time shown on a screen, with its zone label: YYYY-MM-DD HH:MM Dhaka time (BR4.10)."""
    return f"{dhaka_wall_clock(moment)} Dhaka time"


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
