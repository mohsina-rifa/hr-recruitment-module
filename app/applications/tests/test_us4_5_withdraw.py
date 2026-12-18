"""US4.5 Record a withdrawal, and AC3.2.3 (a withdrawn applicant cannot apply to the same
job again)."""

import pytest

from applications.tests.support import (
    ACTIVE_STEPS,
    STEPS,
    assert_cannot_apply_again_after,
    assert_moved,
    assert_refused,
    history_api,
    make_application,
    move_api,
    reloaded,
)
from core.tests.support import assert_error

REASON = "Accepted another offer."


@pytest.mark.parametrize("step", ACTIVE_STEPS)
def test_ac4_5_1_a_withdrawal_with_a_reason_from_any_active_step_is_at_withdrawn(
    recruiter_csrf, open_job, step
):
    application = make_application(open_job, step)

    assert_moved(move_api(recruiter_csrf, application.id, "withdrawn", REASON, 1), "withdrawn", 2)


def test_ac4_5_2_a_withdrawal_without_a_reason_answers_422_naming_reason(recruiter_csrf, open_job):
    application = make_application(open_job, "interview")

    assert_error(
        move_api(recruiter_csrf, application.id, "withdrawn", "", 1),
        422,
        "validation_error",
        "reason",
    )
    assert reloaded(application).step == "interview"


@pytest.mark.parametrize("target", STEPS)
def test_ac4_5_3_any_move_of_a_withdrawn_applicant_answers_409_and_the_step_stays(
    recruiter_csrf, open_job, target
):
    application = make_application(open_job, "withdrawn")

    allowed = assert_refused(
        move_api(recruiter_csrf, application.id, target, REASON, 1), "withdrawn"
    )

    assert allowed == []
    assert reloaded(application).step == "withdrawn"


def test_ac4_5_4_recording_a_withdrawal_for_a_rejected_applicant_answers_409(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "rejected", rejected_from="interview")

    assert_refused(move_api(recruiter_csrf, application.id, "withdrawn", REASON, 1), "rejected")


def test_ac4_5_5_the_history_shows_who_recorded_the_withdrawal_when_and_why(
    recruiter_csrf, recruiter, open_job
):
    application = make_application(open_job, "screening")
    move_api(recruiter_csrf, application.id, "withdrawn", REASON, 1)

    [entry] = history_api(recruiter_csrf, application.id).json()["results"]

    assert entry["actor"] == {"id": recruiter.id, "name": "Tanvir Test"}
    assert entry["created_at"] == "2026-06-14T04:00:00Z"
    assert (entry["from_step"], entry["to_step"], entry["reason"]) == (
        "screening",
        "withdrawn",
        REASON,
    )


def test_ac3_2_3_a_withdrawn_applicant_applying_to_the_same_open_job_again_answers_409(
    recruiter_csrf, csrf_client, open_job
):
    assert_cannot_apply_again_after(recruiter_csrf, csrf_client, open_job, "withdrawn", REASON)
