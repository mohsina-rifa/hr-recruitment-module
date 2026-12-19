"""Follow-up rules and Dhaka time on plain values: no database, no network (BR3.2, BR3.3, BR3.16).

Each test is named after the acceptance criterion or edge case it covers (US3.1 to US3.9).
"""

from datetime import UTC, date, datetime, time

import pytest

from domain_shared.time_core import dhaka_date_of, dhaka_to_utc_minute, dhaka_wall_clock
from followups import rules

# --- kind, date, time, note (AC3.1.1, AC3.1.2, AC3.1.3) ----------------------------------


@pytest.mark.parametrize("kind", ["CALL", "MEETING"])
def test_a_call_or_a_meeting_is_accepted_as_a_kind(kind):
    assert rules.kind_error(kind) is None


@pytest.mark.parametrize("kind", ["EMAIL", "call", "", 1])
def test_an_unknown_kind_is_refused(kind):
    assert rules.kind_error(kind) == "Choose a call or a meeting."


def test_a_missing_kind_is_required():
    assert rules.kind_error(None) == rules.REQUIRED_MESSAGE


@pytest.mark.parametrize("value", ["2030-01-15", "2030-02-28"])
def test_a_valid_dhaka_date_is_accepted(value):
    assert rules.date_error(value) is None


@pytest.mark.parametrize("value", ["15/01/2030", "2030-13-01", "tomorrow", 20300115])
def test_a_bad_date_is_refused_with_the_format(value):
    assert rules.date_error(value) == "Enter a date as YYYY-MM-DD."


@pytest.mark.parametrize("value", ["10:00", "10:00:45", "23:59"])
def test_a_start_time_with_or_without_seconds_is_accepted(value):
    assert rules.time_error(value) is None


@pytest.mark.parametrize("value", ["25:00", "10-00", "noon"])
def test_a_bad_start_time_is_refused(value):
    assert rules.time_error(value) == "Enter a time as HH:MM."


def test_a_blank_note_is_refused_naming_the_note():
    assert rules.note_error("   ") == "Enter a note."


def test_a_note_of_1000_characters_is_accepted():
    assert rules.note_error("a" * 1000) is None


def test_a_note_of_1001_characters_is_refused():
    assert rules.note_error("a" * 1001) == "Must be at most 1000 characters."


def test_a_bangla_note_is_accepted_unchanged():
    assert rules.note_error("ক্লায়েটের সঙ্গে কথা বলুন") is None


# --- outcome and reason (AC3.4.2, AC3.5.2) ----------------------------------------------


def test_an_empty_outcome_is_refused_naming_the_outcome():
    assert rules.outcome_error("") == "Enter an outcome."


def test_an_outcome_of_1000_characters_is_accepted():
    assert rules.outcome_error("o" * 1000) is None


def test_an_empty_reason_is_refused_naming_the_reason():
    assert rules.reason_error("  ") == "Enter a reason."


def test_a_reason_of_1001_characters_is_refused():
    assert rules.reason_error("r" * 1001) == "Must be at most 1000 characters."


# --- the past-time rule at the minute (AC3.2.1 to AC3.2.5, BR3.3) -----------------------


def test_a_time_earlier_in_the_current_minute_is_past():
    now = datetime(2030, 1, 15, 4, 30, 45, tzinfo=UTC)  # 10:30:45 Dhaka
    scheduled = dhaka_to_utc_minute(date(2030, 1, 15), time(10, 30))
    assert rules.is_past_minute(scheduled, now) is True


def test_the_same_minute_with_seconds_ignored_is_past():
    now = datetime(2030, 1, 15, 4, 30, 59, tzinfo=UTC)
    scheduled = dhaka_to_utc_minute(date(2030, 1, 15), time(10, 30, 45))
    assert rules.is_past_minute(scheduled, now) is True


def test_the_next_minute_is_not_past():
    now = datetime(2030, 1, 15, 4, 30, 59, tzinfo=UTC)
    scheduled = dhaka_to_utc_minute(date(2030, 1, 15), time(10, 31))
    assert rules.is_past_minute(scheduled, now) is False


# --- Dhaka time (AC3.7.x, BR3.16, R3.6) -------------------------------------------------


def test_17_30_utc_is_2330_dhaka_on_the_same_date():
    moment = datetime(2026, 12, 19, 17, 30, tzinfo=UTC)
    assert dhaka_date_of(moment) == date(2026, 12, 19)
    assert dhaka_wall_clock(moment) == "2026-12-19 23:30"


def test_18_00_utc_is_midnight_the_next_dhaka_date():
    moment = datetime(2026, 12, 19, 18, 0, tzinfo=UTC)
    assert dhaka_date_of(moment) == date(2026, 12, 20)
    assert dhaka_wall_clock(moment) == "2026-12-20 00:00"


def test_a_dhaka_time_is_stored_as_the_utc_whole_minute():
    stored = dhaka_to_utc_minute(date(2030, 1, 15), time(10, 0, 59))
    assert stored == datetime(2030, 1, 15, 4, 0, tzinfo=UTC)
    assert stored.second == 0
