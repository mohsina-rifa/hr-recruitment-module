"""US4.4 Reject an applicant and undo a rejection, and AC3.2.2 (a rejected applicant
cannot apply to the same job again).

AC4.4.2 (rejecting from Offer) is completed in u5-interviews, where Offer becomes
reachable; the move table itself is unit-tested for Offer in unit/test_moves.py.
"""

import pytest

from applications.tests.support import (
    assert_cannot_apply_again_after,
    assert_moved,
    assert_refused,
    event_count,
    make_application,
    move_api,
    reloaded,
)
from core.tests.support import assert_error


@pytest.mark.parametrize("step", ["applied", "screening", "interview"])
def test_ac4_4_1_a_rejected_applicant_is_at_rejected_and_the_earlier_step_is_remembered(
    recruiter_csrf, open_job, step
):
    application = make_application(open_job, step)

    body = assert_moved(
        move_api(recruiter_csrf, application.id, "rejected", version=1), "rejected", 2
    )

    assert body["rejected_from"] == step
    assert reloaded(application).rejected_from == step


def test_ac4_4_3_undoing_a_rejection_from_screening_with_a_reason_returns_to_screening(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "rejected", rejected_from="screening")

    body = assert_moved(
        move_api(recruiter_csrf, application.id, "screening", "Rejected by mistake.", 1),
        "screening",
        2,
    )

    assert body["rejected_from"] == ""


def test_ac4_4_4_an_undo_targeting_interview_answers_409_naming_the_only_allowed_move(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "rejected", rejected_from="screening")

    allowed = assert_refused(
        move_api(recruiter_csrf, application.id, "interview", "Undo.", 1), "rejected"
    )

    assert allowed == ["screening"]
    assert reloaded(application).step == "rejected"


def test_ac4_4_5_an_undo_without_a_reason_answers_422_naming_reason(recruiter_csrf, open_job):
    application = make_application(open_job, "rejected", rejected_from="applied")

    assert_error(
        move_api(recruiter_csrf, application.id, "applied", version=1),
        422,
        "validation_error",
        "reason",
    )
    assert reloaded(application).step == "rejected"


def test_ac4_4_6_rejecting_a_hired_applicant_answers_409_and_the_step_stays_hired(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "hired")

    assert (
        assert_refused(move_api(recruiter_csrf, application.id, "rejected", version=1), "hired")
        == []
    )

    assert reloaded(application).step == "hired"


@pytest.mark.parametrize("target", ["applied", "interview", "offer", "hired", "withdrawn"])
def test_ac4_4_7_a_rejected_applicant_moved_anywhere_but_their_earlier_step_answers_409(
    recruiter_csrf, open_job, target
):
    application = make_application(open_job, "rejected", rejected_from="screening")

    assert_refused(move_api(recruiter_csrf, application.id, target, "Reason.", 1), "rejected")

    assert (reloaded(application).step, event_count(application)) == ("rejected", 0)


def test_ac3_2_2_a_rejected_applicant_applying_to_the_same_open_job_again_answers_409(
    recruiter_csrf, csrf_client, open_job
):
    assert_cannot_apply_again_after(recruiter_csrf, csrf_client, open_job, "rejected", "")
