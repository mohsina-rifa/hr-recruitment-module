"""BR6.1 and BR5.1: the clock and the Dhaka calendar helpers. No database."""

from datetime import UTC, date, datetime

import pytest

from core.time import deadline_cutoff_utc, dhaka_date, now_utc, to_dhaka, touches_weekend

DEADLINE = date(2026, 6, 14)  # Sunday


def utc(*parts):
    return datetime(*parts, tzinfo=UTC)


def test_now_utc_is_timezone_aware_utc():
    assert now_utc().utcoffset().total_seconds() == 0


def test_deadline_cutoff_is_18_00_utc_on_the_deadline_date():
    assert deadline_cutoff_utc(DEADLINE) == utc(2026, 6, 14, 18, 0)


def test_17_59_59_utc_on_the_deadline_date_is_before_the_cutoff():
    assert utc(2026, 6, 14, 17, 59, 59) < deadline_cutoff_utc(DEADLINE)


def test_18_00_00_utc_on_the_deadline_date_is_not_before_the_cutoff():
    assert not utc(2026, 6, 14, 18, 0, 0) < deadline_cutoff_utc(DEADLINE)


def test_dhaka_date_at_23_59_dhaka_time_is_still_that_day():
    assert dhaka_date(utc(2026, 6, 14, 17, 59)) == date(2026, 6, 14)


def test_dhaka_date_at_00_00_dhaka_time_is_the_next_day():
    assert dhaka_date(utc(2026, 6, 14, 18, 0)) == date(2026, 6, 15)


def test_to_dhaka_shows_the_same_instant_six_hours_ahead():
    assert to_dhaka(utc(2026, 6, 14, 4, 0)).hour == 10


def test_to_dhaka_refuses_a_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        to_dhaka(datetime(2026, 6, 14, 4, 0))


def test_a_thursday_interview_does_not_touch_the_weekend():
    # Thursday 18 June 2026, 10:00-11:00 Dhaka.
    assert not touches_weekend(utc(2026, 6, 18, 4, 0), utc(2026, 6, 18, 5, 0))


def test_a_friday_interview_touches_the_weekend():
    assert touches_weekend(utc(2026, 6, 19, 4, 0), utc(2026, 6, 19, 5, 0))


def test_an_interview_ending_exactly_at_00_00_friday_dhaka_does_not_touch_the_weekend():
    # Thursday 23:00 to Friday 00:00 Dhaka; the end instant is not part of the range.
    assert not touches_weekend(utc(2026, 6, 18, 17, 0), utc(2026, 6, 18, 18, 0))


def test_an_interview_running_past_00_00_friday_dhaka_touches_the_weekend():
    assert touches_weekend(utc(2026, 6, 18, 17, 0), utc(2026, 6, 18, 18, 30))


def test_touches_weekend_refuses_an_end_before_the_start():
    with pytest.raises(ValueError, match="end must be after start"):
        touches_weekend(utc(2026, 6, 18, 5, 0), utc(2026, 6, 18, 4, 0))
