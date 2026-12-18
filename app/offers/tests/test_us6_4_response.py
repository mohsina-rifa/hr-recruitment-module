"""US6.4 Record the candidate's response: Accepted or Declined only for a Sent offer before its
cutoff, Declined frees the opening and Accepted keeps it, and the audit of each response."""

import pytest

from core.tests.support import FROZEN_NOW, assert_error
from offers.tests.support import (
    audit_entries,
    counts_for,
    make_offer,
    reloaded,
    respond_api,
)


@pytest.fixture
def sent(recruiter, applicant):
    return make_offer(applicant, recruiter, "sent")


def test_ac6_4_1_accepted_recorded_on_a_sent_offer_before_its_cutoff_makes_it_accepted(
    recruiter_csrf, sent, open_job
):
    response = respond_api(recruiter_csrf, sent.id, "accepted")

    assert response.status_code == 200, response.content
    body = response.json()
    assert (body["status"], body["responded_at"]) == ("accepted", "2026-06-14T04:00:00Z")
    assert (reloaded(sent).status, reloaded(sent).responded_at) == ("accepted", FROZEN_NOW)
    # BR4.2: Accepted keeps its opening.
    assert counts_for(open_job) == (0, 1)


def test_ac6_4_2_declined_makes_the_offer_declined_and_frees_its_opening(
    recruiter_csrf, sent, open_job
):
    assert counts_for(open_job) == (0, 1)

    response = respond_api(recruiter_csrf, sent.id, "declined")

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "declined"
    assert counts_for(open_job) == (0, 0)


def test_ac6_4_3_a_response_on_a_draft_answers_409(recruiter, recruiter_csrf, applicant):
    draft = make_offer(applicant, recruiter)

    body = assert_error(respond_api(recruiter_csrf, draft.id, "accepted"), 409, "conflict")

    assert "Sent" in body["message"]
    assert reloaded(draft).status == "draft"


@pytest.mark.parametrize("first", ["accepted", "declined"])
@pytest.mark.parametrize("second", ["accepted", "declined"])
def test_ac6_4_4_a_second_response_answers_409(recruiter_csrf, sent, first, second):
    assert respond_api(recruiter_csrf, sent.id, first).status_code == 200

    assert_error(respond_api(recruiter_csrf, sent.id, second), 409, "conflict")
    assert reloaded(sent).status == first
    assert len(audit_entries("offer.responded")) == 1


@pytest.mark.parametrize("status", ["expired", "withdrawn"])
def test_br4_1_a_final_offer_takes_no_response(recruiter, recruiter_csrf, applicant, status):
    offer = make_offer(applicant, recruiter, status)

    assert_error(respond_api(recruiter_csrf, offer.id, "accepted"), 409, "conflict")
    assert reloaded(offer).status == status


@pytest.mark.parametrize("value", ["maybe", "Accepted", "", None, 1])
def test_ac6_4_5_an_unknown_response_value_answers_422_naming_response(recruiter_csrf, sent, value):
    assert_error(respond_api(recruiter_csrf, sent.id, value), 422, "validation_error", "response")
    assert reloaded(sent).status == "sent"


def test_ac6_4_5_a_missing_response_answers_422_naming_response(recruiter_csrf, sent):
    assert_error(respond_api(recruiter_csrf, sent.id), 422, "validation_error", "response")


@pytest.mark.parametrize("value", ["accepted", "declined"])
def test_ac6_4_6_the_audit_trail_shows_who_recorded_the_response_and_when(
    recruiter, recruiter_csrf, sent, value
):
    respond_api(recruiter_csrf, sent.id, value)

    [entry] = audit_entries("offer.responded")
    assert (entry.actor, entry.target_type, entry.target_id) == (recruiter, "offer", sent.id)
    assert entry.created_at is not None
    assert entry.details == {"response": value}
