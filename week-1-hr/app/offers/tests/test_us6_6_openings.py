"""US6.6 Never offer more than the openings: sending counts hired plus reserved under the job
lock, Draft offers reserve nothing, and the openings edit counts the real reservations. Also
the criteria carried from Epic 2 that need real hires: a full job's page (AC2.3.5) and reopening
a full job (AC2.5.3)."""

from datetime import date

import pytest

from applications.tests.support import apply_api, move_api
from core.tests.support import assert_error
from offers.tests.support import (
    counts_for,
    job_with,
    make_offer,
    reloaded,
    respond_api,
    send_api,
)


def _edit_openings(client, job, openings):
    return client.patch(f"/api/v1/jobs/{job.id}", {"openings": openings}, format="json")


@pytest.fixture
def two_openings_one_hired_one_sent(recruiter, offer_ready):
    """2 openings, 1 hired, 1 Sent offer, and a second applicant with a Draft offer."""
    job = job_with(2, hired=1)
    sent = make_offer(offer_ready(job), recruiter, "sent")
    draft = make_offer(offer_ready(job), recruiter, expires_on=date(2026, 6, 28))
    return job, sent, draft


def test_ac6_6_1_a_third_offer_on_2_openings_with_1_hired_and_1_sent_answers_409_and_stays_draft(
    recruiter_csrf, two_openings_one_hired_one_sent
):
    job, _sent, draft = two_openings_one_hired_one_sent

    body = assert_error(send_api(recruiter_csrf, draft.id), 409, "conflict")

    assert body["message"] == "No opening left on this job."
    assert reloaded(draft).status == "draft"
    assert counts_for(job) == (1, 1)


def test_ac6_6_2_once_that_sent_offer_is_declined_the_other_offer_is_sent(
    recruiter_csrf, two_openings_one_hired_one_sent
):
    job, sent, draft = two_openings_one_hired_one_sent
    assert respond_api(recruiter_csrf, sent.id, "declined").status_code == 200

    response = send_api(recruiter_csrf, draft.id)

    assert response.status_code == 200, response.content
    assert counts_for(job) == (1, 1)


def test_ac6_6_4_draft_offers_hold_no_opening(recruiter, offer_ready):
    job = job_with(1)
    for _ in range(3):
        make_offer(offer_ready(job), recruiter)

    assert counts_for(job) == (0, 0)


def test_ac6_6_5_lowering_openings_below_hired_plus_reserved_answers_422_naming_openings(
    recruiter_client, two_openings_one_hired_one_sent
):
    job, _sent, _draft = two_openings_one_hired_one_sent

    response = _edit_openings(recruiter_client, job, 1)

    body = assert_error(response, 422, "validation_error", "openings")
    assert "2 (hired plus reserved)" in body["fields"]["openings"][0]
    assert reloaded(job).openings == 2


def test_ac6_6_6_raising_openings_to_3_is_saved_and_one_more_offer_can_be_sent(
    recruiter_client, recruiter_csrf, two_openings_one_hired_one_sent
):
    job, _sent, draft = two_openings_one_hired_one_sent

    assert _edit_openings(recruiter_client, job, 3).status_code == 200

    assert reloaded(job).openings == 3
    assert send_api(recruiter_csrf, draft.id).status_code == 200
    assert counts_for(job) == (1, 2)


def _hire(recruiter, recruiter_csrf, offer_ready, job):
    """A real hire: an offer sent and accepted through the API, then the move to Hired."""
    application = offer_ready(job)
    offer = make_offer(application, recruiter, expires_on=date(2026, 6, 28))
    assert send_api(recruiter_csrf, offer.id).status_code == 200
    assert respond_api(recruiter_csrf, offer.id, "accepted").status_code == 200
    moved = move_api(recruiter_csrf, application.id, "hired", version=application.version)
    assert moved.status_code == 200, moved.content
    return application


def test_ac2_3_5_a_job_full_through_real_hires_shows_a_full_notice_and_no_apply_button(
    recruiter, recruiter_csrf, offer_ready, client, api_client
):
    job = job_with(1, title="Full job")
    _hire(recruiter, recruiter_csrf, offer_ready, job)

    page = client.get(f"/jobs/{job.id}").content.decode()
    body = api_client.get(f"/api/v1/public/jobs/{job.id}").json()

    assert "All openings are filled" in page
    assert 'data-testid="job-apply-section"' not in page
    assert (body["is_open"], body["closed_reason"]) == (False, "full")
    assert api_client.get("/api/v1/public/jobs").json()["results"] == []


def test_ac2_5_3_reopening_a_job_with_1_opening_and_1_real_hire_answers_422_naming_openings(
    recruiter, recruiter_csrf, recruiter_client, offer_ready, api_client
):
    job = job_with(1)
    _hire(recruiter, recruiter_csrf, offer_ready, job)

    response = recruiter_client.post(
        f"/api/v1/jobs/{job.id}/reopen", {"deadline": "2027-01-31"}, format="json"
    )

    assert_error(response, 422, "validation_error", "openings")
    assert (reloaded(job).status, reloaded(job).deadline) == ("published", date(2026, 12, 31))
    assert api_client.get(f"/api/v1/public/jobs/{job.id}").json()["is_open"] is False


def test_ac2_3_5_a_new_application_to_the_full_job_answers_409(
    recruiter, recruiter_csrf, offer_ready, csrf_client
):
    job = job_with(1)
    _hire(recruiter, recruiter_csrf, offer_ready, job)

    assert_error(apply_api(csrf_client, job.id), 409, "conflict")
