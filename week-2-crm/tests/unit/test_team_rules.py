"""Week window and team rows on plain values: no database, no network (BR5.3 to BR5.6).

Covers AC5.2.1 to AC5.2.4 (the window), and the join of the salesperson list to the counts.
"""

from datetime import UTC, date, datetime

from domain_shared.time_core import dhaka_wall_clock, week_window
from team.rules import team_rows


def _window_text(today: date) -> tuple[str, str]:
    """The window as Dhaka wall-clock text, for readable assertions."""
    start, end = week_window(today)
    return dhaka_wall_clock(start), dhaka_wall_clock(end)


def test_ac521_a_wednesday_gives_the_week_from_the_sunday_before_to_the_next_sunday():
    assert _window_text(date(2026, 12, 16)) == ("2026-12-13 00:00", "2026-12-20 00:00")


def test_ac522_sunday_0000_dhaka_is_inside_the_window():
    start, end = week_window(date(2026, 12, 13))
    moment = datetime(2026, 12, 12, 18, 0, tzinfo=UTC)  # Sunday 00:00 Dhaka
    assert start <= moment < end


def test_ac523_the_next_sunday_0000_dhaka_is_outside_the_window():
    start, end = week_window(date(2026, 12, 16))
    moment = datetime(2026, 12, 19, 18, 0, tzinfo=UTC)  # Sunday 20 Dec 00:00 Dhaka
    assert not (start <= moment < end)


def test_ac524_a_saturday_inside_the_week_is_counted():
    assert _window_text(date(2026, 12, 19)) == ("2026-12-13 00:00", "2026-12-20 00:00")


def test_br54_a_sunday_is_the_first_day_of_its_own_week():
    assert _window_text(date(2026, 12, 13)) == ("2026-12-13 00:00", "2026-12-20 00:00")


def test_br54_the_window_is_half_open_and_seven_days_long():
    start, end = week_window(date(2026, 12, 16))
    assert end - start == (datetime(2026, 12, 20, tzinfo=UTC) - datetime(2026, 12, 13, tzinfo=UTC))


def test_team_rows_keep_the_order_given_and_show_zero_for_no_matching_rows():
    rows = team_rows([(3, "Rahim"), (4, "Karim")], {3: {"overdue": 2, "done": 5}})
    assert rows == [
        {"user_id": 3, "name": "Rahim", "overdue": 2, "done_this_week": 5},
        {"user_id": 4, "name": "Karim", "overdue": 0, "done_this_week": 0},
    ]


def test_team_rows_is_empty_for_an_empty_team():
    assert team_rows([], {}) == []


def test_team_rows_keeps_bangla_names_unchanged():
    name = "ফাতেমা আক্তার"
    rows = team_rows([(9, name)], {})
    assert rows[0]["name"] == name
