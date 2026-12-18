"""US6.9 Hire an applicant with an accepted offer: Offer -> Hired needs an Accepted offer, the
hired applicant is counted once, and the job closes itself when hired reaches openings. Also
AC4.6.6, the success side of the Offer -> Hired gate that U4 could only refuse."""

import pytest

from applications.tests.support import (
    STEPS,
    apply_api,
    assert_moved,
    assert_refused,
    event_count,
    move_api,
)
from core.tests.support import assert_error
from offers.tests.support import counts_for, job_with, make_offer


def _hire(client, application):
    return move_api(client, application.id, "hired", version=application.version)


def test_ac6_9_1_an_applicant_at_offer_with_an_accepted_offer_is_moved_to_hired(
    recruiter, recruiter_csrf, applicant
):
    make_offer(applicant, recruiter, "accepted")

    body = assert_moved(_hire(recruiter_csrf, applicant), "hired", applicant.version + 1)

    assert body["allowed_moves"] == []


def test_ac4_6_6_offer_to_hired_with_an_accepted_offer_succeeds(
    recruiter, recruiter_csrf, applicant
):
    make_offer(applicant, recruiter, "accepted")

    assert _hire(recruiter_csrf, applicant).status_code == 200
    assert event_count(applicant) == 2


@pytest.mark.parametrize("status", ["draft", "sent", "declined", "expired", "withdrawn"])
def test_ac6_9_2_an_applicant_at_offer_without_an_accepted_offer_cannot_be_hired(
    recruiter, recruiter_csrf, applicant, status
):
    make_offer(applicant, recruiter, status)

    response = _hire(recruiter_csrf, applicant)

    assert "hired" in assert_refused(response, "offer")
    assert "accepted offer" in response.json()["message"]
    applicant.refresh_from_db()
    assert applicant.step == "offer"


def test_ac6_9_2_another_applicants_accepted_offer_does_not_count(
    recruiter, recruiter_csrf, applicant, offer_ready, open_job
):
    make_offer(offer_ready(open_job), recruiter, "accepted")

    assert_refused(_hire(recruiter_csrf, applicant), "offer")


def test_ac6_9_3_hiring_the_applicant_with_the_accepted_offer_counts_them_once(
    recruiter, recruiter_csrf, offer_ready
):
    job = job_with(2, hired=1)
    application = offer_ready(job)
    make_offer(application, recruiter, "accepted")
    assert counts_for(job) == (1, 1)

    assert _hire(recruiter_csrf, application).status_code == 200

    hired, reserved = counts_for(job)
    assert (hired, reserved) == (2, 0)
    assert hired + reserved == 2


def test_ac6_9_4_hiring_the_second_of_2_openings_closes_the_job_to_new_applications(
    recruiter, recruiter_csrf, offer_ready, api_client, csrf_client
):
    job = job_with(2, hired=1)
    application = offer_ready(job)
    make_offer(application, recruiter, "accepted")
    assert api_client.get(f"/api/v1/public/jobs/{job.id}").json()["is_open"] is True

    assert _hire(recruiter_csrf, application).status_code == 200

    body = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    assert (body["is_open"], body["closed_reason"]) == (False, "full")
    assert_error(apply_api(csrf_client, job.id), 409, "conflict")


@pytest.mark.parametrize("to_step", [step for step in STEPS if step != "hired"])
def test_ac6_9_5_a_hired_applicant_cannot_be_moved_anywhere(
    recruiter, recruiter_csrf, applicant, to_step
):
    make_offer(applicant, recruiter, "accepted")
    _hire(recruiter_csrf, applicant)

    response = move_api(recruiter_csrf, applicant.id, to_step, "A reason.", applicant.version + 1)

    assert assert_refused(response, "hired") == []


def test_ac6_9_6_reopening_a_job_closed_because_it_is_full_answers_422_naming_openings(
    recruiter, recruiter_csrf, recruiter_client, offer_ready
):
    job = job_with(1)
    application = offer_ready(job)
    make_offer(application, recruiter, "accepted")
    assert _hire(recruiter_csrf, application).status_code == 200

    response = recruiter_client.post(
        f"/api/v1/jobs/{job.id}/reopen", {"deadline": "2027-01-31"}, format="json"
    )

    body = assert_error(response, 422, "validation_error", "openings")
    assert "1 already hired" in body["fields"]["openings"][0]
