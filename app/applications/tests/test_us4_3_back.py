"""US4.3 Move an applicant back one step with a reason.

AC4.3.6 (cancelling a Scheduled interview on a back move) is completed in u5-interviews;
here test_pipeline_service.py checks that the move calls cancel_scheduled.
"""

import unicodedata

import pytest

from applications.tests.support import (
    BANGLA_REASON,
    assert_moved,
    assert_refused,
    event_count,
    history_api,
    make_application,
    move_api,
    reloaded,
)
from core.tests.support import assert_error


def test_ac4_3_1_an_applicant_at_screening_moved_back_to_applied_with_a_reason_is_at_applied(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "screening")

    assert_moved(
        move_api(recruiter_csrf, application.id, "applied", "Moved by mistake.", 1), "applied", 2
    )


@pytest.mark.parametrize("reason", [None, "", "   ", "\n\t"])
def test_ac4_3_2_moving_back_without_a_reason_answers_422_naming_reason(
    recruiter_csrf, open_job, reason
):
    application = make_application(open_job, "screening")
    sent = {} if reason is None else {"reason": reason}

    response = move_api(recruiter_csrf, application.id, "applied", version=1, **sent)

    assert_error(response, 422, "validation_error", "reason")
    assert (reloaded(application).step, reloaded(application).version) == ("screening", 1)
    assert event_count(application) == 0


def test_ac4_3_3_an_applicant_at_interview_moved_back_two_steps_answers_409_and_stays(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "interview")

    allowed = assert_refused(
        move_api(recruiter_csrf, application.id, "applied", "Two back.", 1), "interview"
    )

    assert allowed == ["offer", "screening", "rejected", "withdrawn"]
    assert reloaded(application).step == "interview"


def test_ac4_3_4_a_reason_of_501_characters_answers_422_naming_reason(recruiter_csrf, open_job):
    application = make_application(open_job, "screening")

    response = move_api(recruiter_csrf, application.id, "applied", "ক" * 501, 1)

    assert_error(response, 422, "validation_error", "reason")
    assert reloaded(application).step == "screening"


def test_ac4_3_4_edge_a_reason_of_exactly_500_bangla_characters_is_accepted(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "screening")

    assert_moved(move_api(recruiter_csrf, application.id, "applied", "ক" * 500, 1), "applied", 2)


def test_ac4_3_5_a_bangla_reason_is_shown_unchanged_in_the_history(recruiter_csrf, open_job):
    application = make_application(open_job, "screening")

    move_api(recruiter_csrf, application.id, "applied", BANGLA_REASON, 1)

    [entry] = history_api(recruiter_csrf, application.id).json()["results"]
    assert entry["reason"] == BANGLA_REASON


def test_ac4_3_5_edge_a_decomposed_reason_is_stored_in_its_composed_form(recruiter_csrf, open_job):
    application = make_application(open_job, "screening")
    decomposed = unicodedata.normalize("NFD", "Café রিভিউ")

    move_api(recruiter_csrf, application.id, "applied", decomposed, 1)

    [entry] = history_api(recruiter_csrf, application.id).json()["results"]
    assert entry["reason"] == unicodedata.normalize("NFC", "Café রিভিউ")
