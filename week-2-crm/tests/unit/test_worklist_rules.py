"""Worklist grouping and Dhaka time rules on plain values (US4.1 to US4.4).

No database and no network: these tests run on fixed clock values. Each test is named after the
acceptance criterion or edge case it covers.
"""

from datetime import UTC, date, datetime, timedelta

import pytest

from domain_shared import time_core
from domain_shared.time_core import (
    DHAKA_TZ,
    dhaka_day_bounds,
    dhaka_label,
    dhaka_to_utc_minute,
    dhaka_today,
    dhaka_wall_clock,
)
from followups.worklist_rules import OVERDUE, TODAY, UPCOMING, group_for

DAY = date(2026, 12, 20)  # a Dhaka calendar date used as "today" in these tests


def dhaka(day: date, hour: int, minute: int) -> datetime:
    """A Dhaka wall-clock time as the UTC instant the database would store."""
    return dhaka_to_utc_minute(day, datetime(2000, 1, 1, hour, minute).time())


def test_planned_yesterday_is_overdue_on_its_own_day_rule():
    """AC4.1.1: a Planned follow-up dated yesterday in Dhaka is Overdue."""
    assert group_for(dhaka(DAY - timedelta(days=1), 10, 0), DAY) == OVERDUE


def test_overdue_is_any_earlier_dhaka_day():
    """AC4.1.1 (open-ended bound): Overdue is UTC before D-1 18:00, so any earlier day counts."""
    assert group_for(dhaka(DAY - timedelta(days=30), 9, 0), DAY) == OVERDUE


def test_today_at_midnight_dhaka_is_today_at_any_hour():
    """AC4.2.1: at 00:00:00 Dhaka on 20 December, a follow-up dated 20 December is Today."""
    assert group_for(dhaka(DAY, 0, 0), DAY) == TODAY


def test_today_at_2359_dhaka_is_still_today():
    """AC4.2.1: the last minute of the Dhaka day is still Today."""
    assert group_for(dhaka(DAY, 23, 59), DAY) == TODAY


def test_next_day_at_2359_dhaka_is_upcoming_not_today():
    """AC4.2.2: a follow-up dated 20 December seen at 23:59 on 19 December is Upcoming."""
    assert group_for(dhaka(DAY, 23, 59), DAY - timedelta(days=1)) == UPCOMING


def test_later_day_is_upcoming():
    """AC4.2.3: a follow-up dated 21 December is Upcoming on 20 December."""
    assert group_for(dhaka(DAY + timedelta(days=1), 9, 0), DAY) == UPCOMING


def test_refresh_after_midnight_judges_on_the_new_day():
    """AC4.2.4: the same follow-up moves from Today to Overdue once the Dhaka day changes."""
    scheduled = dhaka(DAY, 9, 0)
    assert group_for(scheduled, DAY) == TODAY
    assert group_for(scheduled, DAY + timedelta(days=1)) == OVERDUE


def test_weekend_day_has_no_special_rule():
    """AC4.2.5: a Friday or Saturday follow-up is grouped by its day, like any other day."""
    weekend = next(
        DAY + timedelta(days=n) for n in range(14) if (DAY + timedelta(days=n)).weekday() in (4, 5)
    )
    assert group_for(dhaka(weekend, 11, 0), weekend) == TODAY


def test_dhaka_today_is_read_on_every_call(monkeypatch):
    """BR4.3 / R4.1: the Dhaka date is read at each call, so a later call sees a later clock."""
    clock = [datetime(2026, 12, 20, 23, 59, tzinfo=DHAKA_TZ)]
    monkeypatch.setattr(time_core, "dhaka_now", lambda: clock[0])
    assert dhaka_today() == date(2026, 12, 20)
    clock[0] = datetime(2026, 12, 21, 0, 0, tzinfo=DHAKA_TZ)
    assert dhaka_today() == date(2026, 12, 21)


def test_seventeen_thirty_utc_on_18_december_is_18_december_in_dhaka():
    """R4.2 / AC4.3.1: 17:30 UTC on 18 December shows 23:30 on 18 December in Dhaka time."""
    moment = datetime(2026, 12, 18, 17, 30, tzinfo=UTC)
    assert dhaka_wall_clock(moment) == "2026-12-18 23:30"
    assert group_for(moment, date(2026, 12, 18)) == TODAY


def test_eighteen_hundred_utc_on_18_december_is_19_december_in_dhaka():
    """R4.2 / AC4.2.2: 18:00 UTC on 18 December is 00:00 on 19 December, the next Dhaka day."""
    moment = datetime(2026, 12, 18, 18, 0, tzinfo=UTC)
    assert dhaka_wall_clock(moment) == "2026-12-19 00:00"
    assert group_for(moment, date(2026, 12, 18)) == UPCOMING


def test_2359_and_0000_dhaka_fall_on_different_days():
    """AC4.2.1 / AC4.2.2 edge: 23:59 and 00:00 Dhaka are on different Dhaka days."""
    last_minute = dhaka(date(2026, 12, 19), 23, 59)
    first_minute = dhaka(date(2026, 12, 20), 0, 0)
    assert group_for(last_minute, date(2026, 12, 19)) == TODAY
    assert group_for(first_minute, date(2026, 12, 19)) == UPCOMING


def test_dhaka_day_bounds_start_at_previous_evening_utc():
    """R4.2: the UTC range of Dhaka day D starts at D-1 18:00 UTC and ends at D 18:00 UTC."""
    start, end = dhaka_day_bounds(DAY)
    assert start == datetime(2026, 12, 19, 18, 0, tzinfo=UTC)
    assert end == datetime(2026, 12, 20, 18, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("hour", "minute", "day_offset"),
    [(0, 0, 0), (23, 59, 0), (0, 1, 1), (17, 59, 0)],
)
def test_bounds_agree_with_group_for_on_each_minute_edge(hour, minute, day_offset):
    """Consistency: the database range and the plain grouping put every minute on the same day."""
    moment = dhaka(DAY + timedelta(days=day_offset), hour, minute)
    start, end = dhaka_day_bounds(DAY)
    in_today_range = start <= moment < end
    assert in_today_range == (group_for(moment, DAY) == TODAY)


def test_stored_times_are_utc():
    """AC4.3.3: a follow-up time is stored as a UTC instant."""
    assert dhaka(DAY, 10, 30).utcoffset() == timedelta(0)


def test_dhaka_offset_is_plus_six_all_year():
    """AC4.3.4: Dhaka is UTC+6 in every month, with no daylight saving change."""
    assert DHAKA_TZ.utcoffset(datetime(2026, 1, 15)) == timedelta(hours=6)
    assert DHAKA_TZ.utcoffset(datetime(2026, 7, 15)) == timedelta(hours=6)


def test_every_shown_time_carries_the_dhaka_label():
    """AC4.3.2: a time on the screen is labelled Dhaka time."""
    assert dhaka_label(datetime(2026, 12, 18, 17, 30, tzinfo=UTC)) == (
        "2026-12-18 23:30 Dhaka time"
    )
