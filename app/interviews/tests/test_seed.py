"""NFR12.17: the seed books one Scheduled and one Completed interview through
InterviewService for the seed applicant at Interview, only when no interview exists; a second
run adds, changes and deletes nothing. The seed message names the interview count."""

from datetime import UTC, datetime
from unittest import mock

import pytest
from django.core.management import call_command

from core.time import WEEKEND, to_dhaka
from interviews.services import InterviewService

# Thursday 18 June 2026, 12:00 in Dhaka: the next working day is Sunday 21 June and the
# previous one is Wednesday 17 June, so both weekend skips are exercised.
THURSDAY_NOON = datetime(2026, 6, 18, 6, 0, tzinfo=UTC)


@pytest.fixture
def seed(settings, cv_dir, monkeypatch):
    from core import time as app_time

    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = "Invented-Seed-Pass-1"
    monkeypatch.setattr(app_time, "now_utc", lambda: THURSDAY_NOON)

    def run() -> str:
        out = mock.MagicMock()
        call_command("seed", stdout=out)
        return "".join(call.args[0] for call in out.write.call_args_list)

    return run


def _interviews():
    from interviews.models import Interview

    return list(Interview.objects.order_by("id").values())


def test_nfr12_17_the_first_seed_books_through_the_service_one_scheduled_and_one_completed(
    db, seed
):
    from interviews.models import Interview

    with (
        mock.patch.object(InterviewService, "schedule", wraps=InterviewService.schedule) as book,
        mock.patch.object(InterviewService, "complete", wraps=InterviewService.complete) as done,
    ):
        seed()

    assert (book.call_count, done.call_count) == (2, 1)
    rows = list(Interview.objects.select_related("application", "interviewer").order_by("id"))
    assert [row.status for row in rows] == ["scheduled", "completed"]
    assert {row.application.email for row in rows} == {"arif.seed@example.com"}
    assert [row.interviewer.email for row in rows] == [
        "farhana@acme.example",
        "rakib@acme.example",
    ]
    upcoming, earlier = (to_dhaka(row.starts_at) for row in rows)
    assert (upcoming.date().isoformat(), upcoming.hour) == ("2026-06-21", 10)
    assert (earlier.date().isoformat(), earlier.hour) == ("2026-06-17", 10)
    assert all(to_dhaka(row.starts_at).weekday() not in WEEKEND for row in rows)
    assert rows[1].note and rows[1].completed_at == THURSDAY_NOON


def test_nfr12_17_a_second_seed_changes_no_interview(db, seed):
    seed()
    before = _interviews()

    seed()

    assert _interviews() == before


def test_nfr12_17_a_database_with_an_interview_gets_no_seed_interviews(
    db, seed, interviewer, open_job
):
    from applications.tests.support import make_application
    from interviews.tests.support import ELEVEN, TEN, make_interview

    make_interview(make_application(open_job, "interview"), interviewer, TEN, ELEVEN)
    before = _interviews()

    seed()

    assert _interviews() == before


def test_nfr12_17_no_applicant_at_interview_means_no_seed_interviews(db, seed):
    from interviews.seed import seed_interviews

    assert seed_interviews(None, THURSDAY_NOON) == 0
    assert _interviews() == []


def test_the_seed_message_names_the_interview_count(db, seed):
    first = seed()
    second = seed()

    assert first.strip() == (
        "Seed done: 3 users, 5 jobs, 4 applications, 5 pipeline moves and 2 interviews added."
    )
    assert second.strip() == (
        "Seed done: 0 users, 0 jobs, 0 applications, 0 pipeline moves and 0 interviews added."
    )
