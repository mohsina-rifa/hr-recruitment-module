"""Job rules (BR4.7, BR5.1-BR5.3, BR6.2) tested with plain values. No database."""

from datetime import UTC, date, datetime
from types import SimpleNamespace
from unittest import mock

import pytest

from applications.selectors import hired_count
from core.errors import Conflict, Invalid
from jobs.rules import check_deadline_edit, check_openings, check_publish
from offers.selectors import reserved_count

TODAY = date(2026, 6, 14)
YESTERDAY = date(2026, 6, 13)
MORNING = datetime(2026, 6, 14, 4, 0, tzinfo=UTC)  # 10:00 Dhaka
LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)  # 23:59:59 Dhaka
NEXT_DAY = datetime(2026, 6, 14, 18, 0, tzinfo=UTC)  # 00:00 Dhaka on 15 June


def job(status="published", deadline=TODAY, openings=2):
    return SimpleNamespace(status=status, deadline=deadline, openings=openings)


def test_a_draft_with_todays_deadline_can_be_published():
    check_publish("draft", TODAY, MORNING)


def test_a_draft_can_be_published_at_23_59_59_dhaka_on_its_deadline_date():
    check_publish("draft", TODAY, LAST_SECOND)


def test_publishing_at_00_00_dhaka_the_day_after_the_deadline_is_refused_naming_deadline():
    with pytest.raises(Invalid) as raised:
        check_publish("draft", TODAY, NEXT_DAY)

    assert list(raised.value.fields) == ["deadline"]


def test_publishing_with_yesterdays_deadline_is_refused_naming_deadline():
    with pytest.raises(Invalid) as raised:
        check_publish("draft", YESTERDAY, MORNING)

    assert list(raised.value.fields) == ["deadline"]


@pytest.mark.parametrize("status", ["published", "closed"])
def test_only_a_draft_can_be_published(status):
    with pytest.raises(Conflict):
        check_publish(status, TODAY, MORNING)


def test_a_published_jobs_deadline_cannot_move_into_the_past():
    with pytest.raises(Invalid) as raised:
        check_deadline_edit("published", YESTERDAY, MORNING)

    assert list(raised.value.fields) == ["deadline"]


def test_a_published_jobs_deadline_can_move_to_today():
    check_deadline_edit("published", TODAY, MORNING)


def test_a_drafts_deadline_may_be_in_the_past_until_it_is_published():
    check_deadline_edit("draft", YESTERDAY, MORNING)


def test_openings_below_hired_plus_reserved_are_refused_naming_openings():
    with pytest.raises(Invalid) as raised:
        check_openings(2, hired=2, reserved=1)

    assert list(raised.value.fields) == ["openings"]


def test_openings_equal_to_hired_plus_reserved_are_allowed():
    check_openings(3, hired=2, reserved=1)


def test_jobs_reads_hired_and_reserved_counts_from_their_owning_areas():
    from jobs.services import committed_openings

    with (
        mock.patch("applications.selectors.hired_count", return_value=2) as hired,
        mock.patch("offers.selectors.reserved_count", return_value=1) as reserved,
    ):
        assert committed_openings(7, MORNING) == (2, 1)

    hired.assert_called_once_with(7)
    reserved.assert_called_once_with(7, MORNING)


def test_hired_and_reserved_counts_are_zero_until_u4_and_u6_replace_them():
    assert hired_count(7) == 0
    assert reserved_count(7, MORNING) == 0
