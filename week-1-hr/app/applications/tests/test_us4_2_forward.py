"""US4.2 Move an applicant forward one step, and AC2.4.5 (a closed job never blocks a move)."""

from applications.tests.support import (
    assert_moved,
    assert_refused,
    event_count,
    history_api,
    make_application,
    move_api,
    reloaded,
)
from core.tests.support import FROZEN_NOW
from jobs.tests.factories import make_job, make_published_job


def test_ac4_2_1_an_applicant_at_applied_moved_to_screening_is_at_screening(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    assert_moved(move_api(recruiter_csrf, application.id, "screening", version=1), "screening", 2)

    assert reloaded(application).step == "screening"


def test_ac4_2_2_an_applicant_at_screening_moved_to_interview_is_at_interview(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "screening")

    assert_moved(move_api(recruiter_csrf, application.id, "interview", version=1), "interview", 2)


def test_ac4_2_3_skipping_screening_answers_409_naming_the_step_and_allowed_moves(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    allowed = assert_refused(
        move_api(recruiter_csrf, application.id, "interview", version=1), "applied"
    )

    assert allowed == ["screening", "rejected", "withdrawn"]
    assert (reloaded(application).step, event_count(application)) == ("applied", 0)


def test_ac4_2_4_an_applicant_at_applied_moved_to_hired_answers_409_and_stays_applied(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    assert_refused(move_api(recruiter_csrf, application.id, "hired", version=1), "applied")

    assert reloaded(application).step == "applied"


def test_ac4_2_5_a_forward_move_succeeds_without_a_reason(recruiter_csrf, open_job):
    application = make_application(open_job)

    assert_moved(move_api(recruiter_csrf, application.id, "screening", version=1), "screening", 2)
    assert_moved(
        move_api(recruiter_csrf, application.id, "interview", "", version=2), "interview", 3
    )


def test_ac4_2_6_an_optional_reason_on_a_forward_move_is_recorded_with_the_move(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    move_api(recruiter_csrf, application.id, "screening", "  Strong portfolio.  ", 1)

    [entry] = history_api(recruiter_csrf, application.id).json()["results"]
    assert (entry["from_step"], entry["to_step"]) == ("applied", "screening")
    assert entry["reason"] == "Strong portfolio."


def test_ac2_4_5_moves_on_a_job_closed_at_its_deadline_are_allowed_as_before(recruiter_csrf, db):
    # The deadline was 1 June; on FROZEN_NOW (14 June) the job no longer takes applications.
    closed = make_published_job(FROZEN_NOW, deadline="2026-06-01")
    forward = make_application(closed)
    back = make_application(closed, "screening")
    reject = make_application(closed, "interview")

    assert_moved(move_api(recruiter_csrf, forward.id, "screening", version=1), "screening", 2)
    assert_moved(move_api(recruiter_csrf, back.id, "applied", "Wrong step.", 1), "applied", 2)
    assert_moved(move_api(recruiter_csrf, reject.id, "rejected", version=1), "rejected", 2)


def test_ac2_4_5_moves_on_a_job_the_recruiter_closed_are_allowed_too(recruiter_csrf, db):
    closed = make_job(status="closed", published_at=FROZEN_NOW)
    application = make_application(closed)

    assert_moved(move_api(recruiter_csrf, application.id, "screening", version=1), "screening", 2)
