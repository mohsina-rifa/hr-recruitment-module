"""Open-state, close and reopen rules (BR1.1, BR1.2, BR5.1-BR5.4) with plain values. No database.

Hired and reserved counts are passed in, standing for the real counts that arrive in
u4-pipeline-screen and u6-offers.
"""

from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from core.errors import Conflict, Invalid
from jobs import rules

DEADLINE = date(2026, 6, 14)
MORNING = datetime(2026, 6, 14, 4, 0, tzinfo=UTC)  # 10:00 Dhaka on the deadline date
LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)  # 23:59:59 Dhaka
CUTOFF = datetime(2026, 6, 14, 18, 0, 0, tzinfo=UTC)  # 00:00:00 Dhaka on 15 June
TODAY = date(2026, 6, 14)


def job(status="published", deadline=DEADLINE, openings=2):
    return SimpleNamespace(status=status, deadline=deadline, openings=openings)


# --- job_is_open and closed_reason (BR1.1, BR1.2) ---------------------------------------


def test_a_published_job_is_open_at_17_59_59_utc_on_its_deadline_date():
    assert rules.job_is_open(job(), LAST_SECOND, hired=0) is True
    assert rules.closed_reason(job(), LAST_SECOND, hired=0) is None


def test_a_published_job_is_closed_from_18_00_00_utc_on_its_deadline_date():
    assert rules.job_is_open(job(), CUTOFF, hired=0) is False
    assert rules.closed_reason(job(), CUTOFF, hired=0) == rules.DEADLINE_PASSED


def test_a_draft_is_never_open():
    assert rules.job_is_open(job(status="draft"), MORNING, hired=0) is False


def test_a_job_closed_by_the_recruiter_is_not_open_and_says_so():
    closed = job(status="closed")

    assert rules.job_is_open(closed, MORNING, hired=0) is False
    assert rules.closed_reason(closed, MORNING, hired=0) == rules.CLOSED_BY_RECRUITER


@pytest.mark.parametrize(("hired", "is_open"), [(1, True), (2, False), (3, False)])
def test_a_job_is_full_when_hired_reaches_openings(hired, is_open):
    assert rules.job_is_open(job(openings=2), MORNING, hired=hired) is is_open


def test_a_full_job_gives_full_as_its_reason():
    assert rules.closed_reason(job(openings=2), MORNING, hired=2) == rules.FULL


def test_closed_by_hand_is_the_reason_even_after_the_deadline_and_when_full():
    closed = job(status="closed", openings=1)

    assert rules.closed_reason(closed, CUTOFF, hired=1) == rules.CLOSED_BY_RECRUITER


def test_a_passed_deadline_comes_before_full_as_the_reason():
    assert rules.closed_reason(job(openings=1), CUTOFF, hired=1) == rules.DEADLINE_PASSED


# --- close (BR5.1) -----------------------------------------------------------------------


def test_only_a_published_job_can_be_closed():
    rules.check_close("published")
    for status in ("draft", "closed"):
        with pytest.raises(Conflict):
            rules.check_close(status)


# --- reopen (BR5.2-BR5.4) ----------------------------------------------------------------


def _reopen(target, deadline=date(2026, 6, 20), openings=None, hired=0, reserved=0, now=CUTOFF):
    rules.check_reopen(target, deadline, openings, hired, reserved, now)


def _refused_field(**kwargs):
    with pytest.raises(Invalid) as raised:
        _reopen(**kwargs)
    return list(raised.value.fields)


def test_a_job_past_its_deadline_can_be_reopened_with_a_later_deadline():
    _reopen(job())


def test_a_closed_job_can_be_reopened_before_its_old_deadline():
    _reopen(job(status="closed"), now=MORNING)


def test_a_draft_cannot_be_reopened():
    with pytest.raises(Conflict):
        _reopen(job(status="draft"))


def test_a_job_that_is_still_open_cannot_be_reopened():
    with pytest.raises(Conflict):
        _reopen(job(), now=MORNING)


def test_the_new_deadline_may_be_today_in_dhaka():
    _reopen(job(), deadline=date(2026, 6, 15))


def test_a_new_deadline_before_today_in_dhaka_is_refused_naming_deadline():
    # At the cutoff it is already 15 June in Dhaka, so 14 June is in the past.
    assert _refused_field(target=job(), deadline=TODAY) == ["deadline"]


def test_reopening_a_full_job_without_more_openings_is_refused_naming_openings():
    # AC2.5.3 at rule level: 1 opening, 1 hired; the named test runs in u6-offers.
    full = job(status="closed", openings=1)

    assert _refused_field(target=full, hired=1) == ["openings"]


def test_new_openings_must_be_more_than_hired():
    assert _refused_field(target=job(), openings=2, hired=2) == ["openings"]


def test_new_openings_cannot_be_below_hired_plus_reserved():
    assert _refused_field(target=job(), openings=3, hired=1, reserved=3) == ["openings"]


def test_new_openings_of_zero_are_refused():
    assert _refused_field(target=job(), openings=0) == ["openings"]


def test_new_openings_equal_to_hired_plus_reserved_and_above_hired_are_accepted():
    _reopen(job(), openings=4, hired=1, reserved=3)


def test_raising_openings_reopens_a_full_job():
    _reopen(job(status="published", openings=1, deadline=date(2026, 6, 30)), openings=2, hired=1)


def test_the_state_is_checked_before_the_fields():
    with pytest.raises(Conflict):
        _reopen(job(), deadline=date(2020, 1, 1), openings=0, now=MORNING)


def test_is_reopenable_is_true_only_for_public_jobs_that_take_no_applications():
    assert rules.is_reopenable(job(status="closed"), MORNING, hired=0) is True
    assert rules.is_reopenable(job(), CUTOFF, hired=0) is True
    assert rules.is_reopenable(job(), MORNING, hired=0) is False
    assert rules.is_reopenable(job(status="draft"), CUTOFF, hired=0) is False
