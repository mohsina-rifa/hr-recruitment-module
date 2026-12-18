"""US6.10 Open offers are withdrawn automatically: leaving Offer to Rejected, Withdrawn or back to
Interview withdraws the open offer in the move's transaction, freeing its opening; undoing the
rejection does not bring it back; and a recruiter can withdraw an offer directly with a reason."""

import unicodedata
from datetime import date
from unittest import mock

import pytest

from applications.tests.support import event_count, move_api
from core.tests.support import assert_error
from offers.tests.support import (
    CUTOFF,
    TODAY,
    audit_entries,
    counts_for,
    job_with,
    make_offer,
    reloaded,
    send_api,
    withdraw_api,
)

REASON = "The candidate asked for more time; a new offer will follow."


def _move(client, application, to_step, reason="", offset=0):
    return move_api(client, application.id, to_step, reason, application.version + offset)


@pytest.fixture
def one_opening(recruiter, offer_ready):
    """A job with 1 opening and an applicant at Offer whose offer is Sent."""
    job = job_with(1)
    application = offer_ready(job)
    return job, application, make_offer(application, recruiter, "sent")


def test_ac6_10_1_rejecting_an_applicant_withdraws_their_sent_offer(
    recruiter, recruiter_csrf, one_opening
):
    _job, application, offer = one_opening

    assert _move(recruiter_csrf, application, "rejected").status_code == 200

    offer = reloaded(offer)
    assert offer.status == "withdrawn"
    assert offer.withdrawn_at is not None
    [entry] = audit_entries("offer.withdrawn")
    assert (entry.actor, entry.target_id, entry.details) == (
        recruiter,
        offer.id,
        {"by_pipeline": True},
    )


def test_ac6_10_2_after_that_rejection_the_reserved_count_is_0(recruiter_csrf, one_opening):
    job, application, _offer = one_opening
    assert counts_for(job) == (0, 1)

    _move(recruiter_csrf, application, "rejected")

    assert counts_for(job) == (0, 0)


def test_ac6_10_3_recording_a_withdrawal_withdraws_an_accepted_offer_and_frees_its_opening(
    recruiter, recruiter_csrf, applicant, open_job
):
    offer = make_offer(applicant, recruiter, "accepted")
    assert counts_for(open_job) == (0, 1)

    assert _move(recruiter_csrf, applicant, "withdrawn", "Took another job.").status_code == 200

    assert reloaded(offer).status == "withdrawn"
    assert counts_for(open_job) == (0, 0)


def test_ac6_10_4_moving_back_to_interview_withdraws_a_draft_and_audits_both_events(
    recruiter, recruiter_csrf, applicant
):
    offer = make_offer(applicant, recruiter)

    response = _move(recruiter_csrf, applicant, "interview", "One more interview is needed.")

    assert response.status_code == 200, response.content
    assert reloaded(offer).status == "withdrawn"
    moved = [e for e in audit_entries("application.moved") if e.target_id == applicant.id]
    assert moved[-1].details == {"step": {"from": "offer", "to": "interview"}}
    assert [entry.target_id for entry in audit_entries("offer.withdrawn")] == [offer.id]


def test_ac6_10_5_undoing_the_rejection_leaves_the_offer_withdrawn(recruiter_csrf, one_opening):
    _job, application, offer = one_opening
    _move(recruiter_csrf, application, "rejected")

    undone = _move(recruiter_csrf, application, "offer", "Rejected by mistake.", offset=1)

    assert undone.status_code == 200, undone.content
    assert reloaded(offer).status == "withdrawn"
    assert len(audit_entries("offer.withdrawn")) == 1


def _failing_record(failing_action):
    from audit import services

    real = services.record

    def record(actor, action, target, details):
        if action == failing_action:
            raise RuntimeError(f"{action} could not be written")
        return real(actor, action, target, details)

    return mock.patch("audit.services.record", side_effect=record)


@pytest.mark.parametrize("failing_action", ["offer.withdrawn", "application.moved"])
def test_ac6_10_6_when_the_move_or_the_withdrawal_fails_neither_is_saved(
    recruiter, applicant, failing_action
):
    from applications.services import PipelineService
    from core.tests.support import FROZEN_NOW

    offer = make_offer(applicant, recruiter, "sent")

    with _failing_record(failing_action), pytest.raises(RuntimeError):
        PipelineService.move(applicant.id, recruiter, FROZEN_NOW, "rejected", "", applicant.version)

    applicant.refresh_from_db()
    assert (applicant.step, applicant.rejected_from) == ("offer", "")
    assert event_count(applicant) == 1
    assert (reloaded(offer).status, reloaded(offer).withdrawn_at) == ("sent", None)
    assert audit_entries("offer.withdrawn") == []


def test_ac6_10_7_withdrawing_a_sent_offer_directly_withdraws_it_and_frees_its_opening(
    recruiter, recruiter_csrf, one_opening
):
    job, _application, offer = one_opening

    response = withdraw_api(recruiter_csrf, offer.id, REASON)

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "withdrawn"
    assert response.json()["withdrawn_at"] == "2026-06-14T04:00:00Z"
    assert counts_for(job) == (0, 0)
    [entry] = audit_entries("offer.withdrawn")
    assert (entry.actor, entry.details) == (recruiter, {"reason": REASON})


@pytest.mark.parametrize("status", ["draft", "accepted"])
def test_br8_2_a_draft_or_accepted_offer_can_be_withdrawn_directly(
    recruiter, recruiter_csrf, applicant, status
):
    offer = make_offer(applicant, recruiter, status)

    assert withdraw_api(recruiter_csrf, offer.id, REASON).status_code == 200
    assert reloaded(offer).status == "withdrawn"


@pytest.mark.parametrize("status", ["declined", "expired", "withdrawn"])
def test_br8_2_a_final_offer_cannot_be_withdrawn(recruiter, recruiter_csrf, applicant, status):
    offer = make_offer(applicant, recruiter, status)

    assert_error(withdraw_api(recruiter_csrf, offer.id, REASON), 409, "conflict")
    assert reloaded(offer).status == status


def test_ac6_10_8_after_the_rejection_another_applicants_draft_on_that_job_is_sent(
    recruiter, recruiter_csrf, offer_ready, one_opening
):
    job, application, _offer = one_opening
    other = make_offer(offer_ready(job), recruiter, expires_on=date(2026, 6, 28))
    assert_error(send_api(recruiter_csrf, other.id), 409, "conflict")

    _move(recruiter_csrf, application, "rejected")

    assert send_api(recruiter_csrf, other.id).status_code == 200
    assert counts_for(job) == (0, 1)


@pytest.mark.parametrize("reason", ["", "   ", None])
def test_br8_2_a_blank_reason_answers_422_naming_reason(recruiter_csrf, one_opening, reason):
    _job, _application, offer = one_opening

    body = assert_error(
        withdraw_api(recruiter_csrf, offer.id, reason), 422, "validation_error", "reason"
    )

    assert body["fields"]["reason"] == ["Enter a reason for withdrawing the offer."]
    assert reloaded(offer).status == "sent"


def test_br8_2_a_missing_reason_answers_422_naming_reason(recruiter_csrf, one_opening):
    _job, _application, offer = one_opening

    assert_error(withdraw_api(recruiter_csrf, offer.id), 422, "validation_error", "reason")


def test_br8_2_a_reason_of_500_characters_is_accepted_and_501_is_refused(
    recruiter, recruiter_csrf, applicant
):
    first = make_offer(applicant, recruiter)
    refused = withdraw_api(recruiter_csrf, first.id, "ক" * 501)
    assert_error(refused, 422, "validation_error", "reason")

    assert withdraw_api(recruiter_csrf, first.id, "ক" * 500).status_code == 200


def test_br8_2_the_reason_is_stored_nfc_normalised_and_trimmed(recruiter_csrf, one_opening):
    _job, _application, offer = one_opening
    decomposed = unicodedata.normalize("NFD", "  প্রার্থী অন্য চাকরি নিয়েছেন।  ")

    withdraw_api(recruiter_csrf, offer.id, decomposed)

    [entry] = audit_entries("offer.withdrawn")
    assert entry.details["reason"] == "প্রার্থী অন্য চাকরি নিয়েছেন।"


def test_nfr5_31_markup_in_a_reason_is_kept_as_plain_text(recruiter_csrf, one_opening):
    _job, _application, offer = one_opening
    markup = "<img src=x onerror=alert(1)>"

    assert withdraw_api(recruiter_csrf, offer.id, markup).status_code == 200

    assert audit_entries("offer.withdrawn")[0].details == {"reason": markup}


def test_br8_1_a_move_finds_a_sent_offer_past_its_cutoff_expired_not_withdrawn(
    recruiter, recruiter_csrf, applicant, clock
):
    offer = make_offer(applicant, recruiter, "sent", expires_on=TODAY)
    clock(CUTOFF)

    assert _move(recruiter_csrf, applicant, "rejected").status_code == 200

    assert reloaded(offer).status == "expired"
    assert audit_entries("offer.withdrawn") == []
    assert len(audit_entries("offer.expired")) == 1


def test_br8_1_a_move_with_no_open_offer_withdraws_nothing(recruiter, recruiter_csrf, applicant):
    offer = make_offer(applicant, recruiter, "declined")

    assert _move(recruiter_csrf, applicant, "withdrawn", "Moved abroad.").status_code == 200

    assert reloaded(offer).status == "declined"
    assert audit_entries("offer.withdrawn") == []
