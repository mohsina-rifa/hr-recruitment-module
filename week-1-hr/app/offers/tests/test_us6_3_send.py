"""US6.3 Send an offer with an expiry date: the expiry date not before today in Dhaka, sending
only from Draft, changing only a Draft's expiry date, and the audit of both."""

from datetime import date

import pytest

from core.tests.support import FROZEN_NOW, assert_error
from offers.tests.support import (
    LATER,
    TODAY,
    YESTERDAY,
    audit_entries,
    make_offer,
    patch_api,
    read_api,
    reloaded,
    respond_api,
    send_api,
)

FRIDAY = date(2026, 6, 19)


@pytest.fixture
def draft(recruiter, applicant):
    return make_offer(applicant, recruiter, expires_on=TODAY)


def test_ac6_3_1_sending_an_offer_that_expired_yesterday_answers_422_naming_expires_on(
    recruiter_csrf, draft
):
    draft.expires_on = YESTERDAY
    draft.save()

    response = send_api(recruiter_csrf, draft.id)

    body = assert_error(response, 422, "validation_error", "expires_on")
    assert "today or a later date" in body["fields"]["expires_on"][0]
    assert reloaded(draft).status == "draft"
    assert audit_entries("offer.sent") == []


def test_ac6_3_2_an_offer_expiring_today_is_sent(recruiter, recruiter_csrf, draft):
    response = send_api(recruiter_csrf, draft.id)

    assert response.status_code == 200, response.content
    body = response.json()
    assert (body["status"], body["expires_on"]) == ("sent", "2026-06-14")
    assert body["sent_at"] == "2026-06-14T04:00:00Z"
    assert (reloaded(draft).status, reloaded(draft).sent_at) == ("sent", FROZEN_NOW)


def test_br3_2_sending_an_offer_without_an_expiry_date_answers_422_naming_expires_on(
    recruiter_csrf, draft
):
    draft.expires_on = None
    draft.save()

    response = send_api(recruiter_csrf, draft.id)

    body = assert_error(response, 422, "validation_error", "expires_on")
    assert "expiry date" in body["fields"]["expires_on"][0]
    assert reloaded(draft).status == "draft"


def test_ac6_3_3_sending_a_sent_offer_again_answers_409(recruiter_csrf, draft):
    assert send_api(recruiter_csrf, draft.id).status_code == 200

    body = assert_error(send_api(recruiter_csrf, draft.id), 409, "conflict")

    assert "Draft" in body["message"]
    assert len(audit_entries("offer.sent")) == 1


@pytest.mark.parametrize("status", ["accepted", "declined", "expired", "withdrawn"])
def test_br3_2_only_a_draft_can_be_sent(recruiter, recruiter_csrf, applicant, status):
    offer = make_offer(applicant, recruiter, status)

    assert_error(send_api(recruiter_csrf, offer.id), 409, "conflict")
    assert reloaded(offer).status == status


def test_ac6_3_4_a_drafts_expiry_date_can_be_changed(recruiter, recruiter_csrf, draft):
    response = patch_api(recruiter_csrf, draft.id, {"expires_on": "2026-06-28"})

    assert response.status_code == 200, response.content
    assert response.json()["expires_on"] == "2026-06-28"
    assert reloaded(draft).expires_on == LATER
    [entry] = audit_entries("offer.updated")
    assert (entry.actor, entry.target_id) == (recruiter, draft.id)
    assert entry.details == {"expires_on": {"before": "2026-06-14", "after": "2026-06-28"}}


def test_ac6_3_4_a_drafts_expiry_date_can_be_cleared_until_it_is_sent(recruiter_csrf, draft):
    response = patch_api(recruiter_csrf, draft.id, {"expires_on": None})

    assert response.status_code == 200, response.content
    assert reloaded(draft).expires_on is None
    assert audit_entries("offer.updated")[0].details["expires_on"]["after"] is None


def test_ac6_3_4_a_past_expiry_date_may_be_saved_on_a_draft_but_not_sent(recruiter_csrf, draft):
    assert patch_api(recruiter_csrf, draft.id, {"expires_on": "2026-06-13"}).status_code == 200

    assert_error(send_api(recruiter_csrf, draft.id), 422, "validation_error", "expires_on")


@pytest.mark.parametrize("status", ["sent", "accepted", "declined", "expired", "withdrawn"])
def test_ac6_3_5_changing_the_expiry_date_of_an_offer_that_is_not_a_draft_answers_409(
    recruiter, recruiter_csrf, applicant, status
):
    offer = make_offer(applicant, recruiter, status)

    body = assert_error(
        patch_api(recruiter_csrf, offer.id, {"expires_on": "2026-06-30"}), 409, "conflict"
    )

    assert "Draft" in body["message"]
    assert reloaded(offer).expires_on == (None if status == "withdrawn" else LATER)
    assert audit_entries("offer.updated") == []


@pytest.mark.parametrize("field", ["salary", "employment_type", "status"])
def test_br3_1_a_patch_with_any_field_but_expires_on_answers_422_naming_it(
    recruiter_csrf, draft, field
):
    response = patch_api(recruiter_csrf, draft.id, {"expires_on": "2026-06-28", field: 1})

    assert_error(response, 422, "validation_error", field)
    assert reloaded(draft).expires_on == TODAY
    assert audit_entries("offer.updated") == []


@pytest.mark.parametrize("body", [{}, {"expires_on": "28 June"}])
def test_br3_1_a_patch_without_a_valid_expiry_date_answers_422_naming_expires_on(
    recruiter_csrf, draft, body
):
    assert_error(patch_api(recruiter_csrf, draft.id, body), 422, "validation_error", "expires_on")


def test_ac6_3_6_the_audit_trail_shows_who_sent_the_offer_and_when(
    recruiter, recruiter_csrf, draft
):
    send_api(recruiter_csrf, draft.id)

    [entry] = audit_entries("offer.sent")
    assert (entry.actor, entry.target_type, entry.target_id) == (recruiter, "offer", draft.id)
    assert entry.created_at is not None
    assert entry.details == {"expires_on": "2026-06-14"}


def test_nfr5_30_sending_without_a_csrf_token_answers_403_csrf_failed(recruiter_csrf, draft):
    assert_error(send_api(recruiter_csrf, draft.id, csrf=False), 403, "csrf_failed")
    assert reloaded(draft).status == "draft"


def test_nfr3_2_an_offer_expiring_on_a_friday_is_sent_and_expires_at_00_00_dhaka_on_saturday(
    recruiter_csrf, draft, clock
):
    from datetime import UTC, datetime

    draft.expires_on = FRIDAY
    draft.save()
    assert send_api(recruiter_csrf, draft.id).json()["status"] == "sent"

    clock(datetime(2026, 6, 19, 17, 59, 59, tzinfo=UTC))
    assert read_api(recruiter_csrf, draft.id).json()["status"] == "sent"
    clock(datetime(2026, 6, 19, 18, 0, tzinfo=UTC))
    assert read_api(recruiter_csrf, draft.id).json()["status"] == "expired"
    assert_error(respond_api(recruiter_csrf, draft.id, "accepted"), 409, "conflict")
