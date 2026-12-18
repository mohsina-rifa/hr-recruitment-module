"""US5.6 Interview results drive the pipeline, through U4's move API, and the criteria carried
from U4 that need real interviews: AC4.3.6, AC4.4.2 and AC4.6.5."""

import pytest

from applications.tests.support import assert_moved, assert_refused, make_application, move_api
from applications.tests.support import reloaded as reloaded_application
from core.tests.support import assert_error
from interviews.tests.support import (
    ELEVEN,
    TEN,
    audit_entries,
    complete_api,
    dhaka,
    make_interview,
    reloaded,
    schedule_api,
)

TUESDAY_10 = dhaka(2026, 6, 16, 10)
TUESDAY_11 = dhaka(2026, 6, 16, 11)


def _completed(application, interviewer):
    return make_interview(
        application, interviewer, TEN, ELEVEN, status="completed", completed_at=ELEVEN, note="Ok."
    )


def test_ac5_6_1_an_applicant_with_one_completed_interview_moves_to_offer(
    recruiter_csrf, at_interview, interviewer
):
    _completed(at_interview, interviewer)

    assert_moved(move_api(recruiter_csrf, at_interview.id, "offer", version=1), "offer", 2)


def test_ac5_6_2_an_applicant_with_only_a_cancelled_interview_cannot_move_to_offer(
    recruiter_csrf, at_interview, interviewer
):
    make_interview(at_interview, interviewer, TEN, ELEVEN, status="cancelled", cancelled_at=TEN)

    assert_refused(move_api(recruiter_csrf, at_interview.id, "offer", version=1), "interview")
    assert reloaded_application(at_interview).step == "interview"


def test_ac5_6_3_moving_to_offer_cancels_the_scheduled_interview_and_audits_it(
    recruiter, recruiter_csrf, at_interview, interviewer
):
    completed = _completed(at_interview, interviewer)
    pending = make_interview(at_interview, interviewer, TUESDAY_10, TUESDAY_11)

    assert_moved(move_api(recruiter_csrf, at_interview.id, "offer", version=1), "offer", 2)

    assert (reloaded(pending).status, reloaded(completed).status) == ("cancelled", "completed")
    [entry] = audit_entries("interview.cancelled")
    assert (entry.actor_id, entry.target_id, entry.details) == (
        recruiter.id,
        pending.id,
        {"by_pipeline": True},
    )


def test_ac5_6_4_rejecting_cancels_the_scheduled_interview_and_frees_the_slot(
    recruiter_csrf, at_interview, interviewer, open_job
):
    pending = make_interview(at_interview, interviewer, TEN, ELEVEN)

    assert_moved(move_api(recruiter_csrf, at_interview.id, "rejected", version=1), "rejected", 2)

    assert reloaded(pending).status == "cancelled"
    other = make_application(open_job, "interview")
    assert schedule_api(recruiter_csrf, other.id, interviewer.id, TEN, ELEVEN).status_code == 201


def test_ac5_6_5_recording_a_withdrawal_cancels_the_scheduled_interview(
    recruiter_csrf, at_interview, interviewer
):
    pending = make_interview(at_interview, interviewer, TEN, ELEVEN)

    response = move_api(recruiter_csrf, at_interview.id, "withdrawn", "Took another job.", 1)

    assert_moved(response, "withdrawn", 2)
    assert reloaded(pending).status == "cancelled"
    assert reloaded(pending).cancelled_at is not None


@pytest.mark.parametrize(
    ("to_step", "reason"),
    [
        ("offer", ""),
        ("screening", "Needs another screening."),
        ("rejected", ""),
        ("withdrawn", "Moved."),
    ],
)
def test_ac5_6_6_a_completed_interview_stays_completed_when_the_applicant_leaves_interview(
    recruiter_csrf, at_interview, interviewer, to_step, reason
):
    completed = _completed(at_interview, interviewer)

    assert_moved(move_api(recruiter_csrf, at_interview.id, to_step, reason, 1), to_step, 2)

    assert reloaded(completed).status == "completed"
    assert audit_entries("interview.cancelled") == []


def test_br5_2_a_move_within_other_steps_leaves_interviews_alone(
    recruiter_csrf, open_job, interviewer
):
    screening = make_application(open_job, "screening")
    # Left over from an earlier time at Interview; only leaving Interview cancels.
    pending = make_interview(screening, interviewer, TEN, ELEVEN)

    assert_moved(move_api(recruiter_csrf, screening.id, "interview", version=1), "interview", 2)

    assert reloaded(pending).status == "scheduled"


# Criteria carried from U4.


def test_ac4_3_6_moving_back_to_screening_cancels_the_scheduled_interview_and_audits_it(
    recruiter, recruiter_csrf, at_interview, interviewer
):
    pending = make_interview(at_interview, interviewer, TEN, ELEVEN)

    response = move_api(recruiter_csrf, at_interview.id, "screening", "Needs another screening.", 1)

    assert_moved(response, "screening", 2)
    assert reloaded(pending).status == "cancelled"
    [entry] = audit_entries("interview.cancelled")
    assert (entry.actor_id, entry.target_id, entry.details) == (
        recruiter.id,
        pending.id,
        {"by_pipeline": True},
    )


def test_ac4_4_2_rejecting_from_offer_remembers_offer(
    recruiter_csrf, interviewer_csrf, at_interview, interviewer, clock
):
    # Offer is reached the real way: scheduled, completed by its interviewer, then moved.
    booked = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, TEN, ELEVEN)
    assert booked.status_code == 201, booked.content
    clock(ELEVEN)
    assert complete_api(interviewer_csrf, booked.json()["id"], "Good answers.").status_code == 200
    assert_moved(move_api(recruiter_csrf, at_interview.id, "offer", version=1), "offer", 2)

    body = assert_moved(
        move_api(recruiter_csrf, at_interview.id, "rejected", version=2), "rejected", 3
    )

    assert body["rejected_from"] == "offer"
    assert [move["to_step"] for move in body["allowed_moves"]] == ["offer"]
    undone = move_api(recruiter_csrf, at_interview.id, "offer", "Rejected by mistake.", 3)
    assert_moved(undone, "offer", 4)


def test_ac4_6_5_interview_to_offer_without_a_completed_interview_answers_409_explaining_why(
    recruiter_csrf, at_interview, interviewer
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)

    response = move_api(recruiter_csrf, at_interview.id, "offer", version=1)

    allowed = assert_refused(response, "interview")
    assert "offer" in allowed
    assert "completed interview" in response.json()["message"]
    assert reloaded_application(at_interview).step == "interview"


def test_ac4_6_5_the_refused_move_leaves_the_scheduled_interview_alone(
    recruiter_csrf, at_interview, interviewer
):
    pending = make_interview(at_interview, interviewer, TEN, ELEVEN)

    move_api(recruiter_csrf, at_interview.id, "offer", version=1)

    assert reloaded(pending).status == "scheduled"
    assert_error(move_api(recruiter_csrf, at_interview.id, "offer", version=1), 409, "conflict")
