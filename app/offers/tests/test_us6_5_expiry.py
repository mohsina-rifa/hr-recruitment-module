"""US6.5 Offers expire at the Dhaka day boundary: a Sent offer expiring 14 June can be accepted
until 23:59:59 Dhaka that day and is Expired from 00:00:00 Dhaka on 15 June (18:00 UTC on 14
June), on every read and with no background job. A write that finds it expired stores Expired
in its own committed transaction, so the stored expiry survives the 409 (BR5.4, NFR12.20)."""

import pytest

from core.tests.support import assert_error
from offers.tests.support import (
    CUTOFF,
    LAST_SECOND,
    TODAY,
    application_offers_api,
    audit_entries,
    counts_for,
    job_offers_api,
    job_with,
    make_offer,
    read_api,
    reloaded,
    respond_api,
    send_api,
    withdraw_api,
)


@pytest.fixture
def expiring_today(recruiter, applicant):
    """A Sent offer expiring on Sunday 14 June 2026."""
    return make_offer(applicant, recruiter, "sent", expires_on=TODAY)


def test_ac6_5_1_accepted_at_23_59_59_dhaka_on_the_expiry_date_is_accepted(
    recruiter_csrf, expiring_today, clock
):
    clock(LAST_SECOND)

    response = respond_api(recruiter_csrf, expiring_today.id, "accepted")

    assert response.status_code == 200, response.content
    assert reloaded(expiring_today).status == "accepted"


def test_ac6_5_3_the_offer_reads_as_sent_until_23_59_59_dhaka(
    recruiter_csrf, expiring_today, clock
):
    clock(LAST_SECOND)

    assert read_api(recruiter_csrf, expiring_today.id).json()["status"] == "sent"


def test_ac6_5_3_past_its_cutoff_the_offer_reads_as_expired_in_every_list_with_no_write(
    recruiter_csrf, expiring_today, applicant, open_job, clock
):
    clock(CUTOFF)

    assert read_api(recruiter_csrf, expiring_today.id).json()["status"] == "expired"
    [row] = application_offers_api(recruiter_csrf, applicant.id).json()["results"]
    assert row["status"] == "expired"
    [row] = job_offers_api(recruiter_csrf, job=open_job.id).json()["results"]
    assert row["status"] == "expired"
    # Reads never write: the row is stored as expired only by the next offer write.
    assert reloaded(expiring_today).status == "sent"
    assert audit_entries("offer.expired") == []


def test_ac6_5_3_the_offer_holds_its_opening_until_23_59_59_and_none_from_00_00_dhaka(
    expiring_today, open_job
):
    assert counts_for(open_job, LAST_SECOND) == (0, 1)
    assert counts_for(open_job, CUTOFF) == (0, 0)


@pytest.fixture
def last_opening_draft(recruiter, offer_ready):
    """A job with 1 opening held by a Sent offer expiring today, and another applicant's Draft."""
    job = job_with(1)
    make_offer(offer_ready(job), recruiter, "sent", expires_on=TODAY)
    return job, make_offer(offer_ready(job), recruiter, expires_on=TODAY.replace(day=20))


def test_ac6_5_4_an_expired_offer_holds_no_opening_so_another_applicants_offer_is_sent(
    last_opening_draft, recruiter_csrf, clock
):
    job, other = last_opening_draft
    clock(CUTOFF)

    response = send_api(recruiter_csrf, other.id)

    assert response.status_code == 200, response.content
    assert counts_for(job, CUTOFF) == (0, 1)


def test_ac6_5_4_before_the_cutoff_the_same_send_finds_no_opening(
    last_opening_draft, recruiter_csrf, clock
):
    _job, other = last_opening_draft
    clock(LAST_SECOND)

    body = assert_error(send_api(recruiter_csrf, other.id), 409, "conflict")

    assert body["message"] == "No opening left on this job."
    assert reloaded(other).status == "draft"


def test_ac6_5_5_an_accepted_offer_past_its_expiry_date_is_still_accepted_and_holds_its_opening(
    recruiter, recruiter_csrf, applicant, open_job, clock
):
    offer = make_offer(applicant, recruiter, "accepted", expires_on=TODAY)
    clock(CUTOFF)

    assert read_api(recruiter_csrf, offer.id).json()["status"] == "accepted"
    assert counts_for(open_job, CUTOFF) == (0, 1)


def test_w5_withdrawing_a_sent_offer_past_its_cutoff_stores_it_expired_and_answers_409(
    recruiter_csrf, expiring_today, clock
):
    clock(CUTOFF)

    body = assert_error(
        withdraw_api(recruiter_csrf, expiring_today.id, "Too late."), 409, "conflict"
    )

    assert "expired" in body["message"]
    assert reloaded(expiring_today).status == "expired"
    assert audit_entries("offer.withdrawn") == []


@pytest.mark.django_db(transaction=True)
def test_ac6_5_2_accepted_at_00_00_dhaka_on_the_day_after_expiry_answers_409_and_shows_expired(
    recruiter, recruiter_csrf, expiring_today, clock
):
    clock(CUTOFF)

    response = respond_api(recruiter_csrf, expiring_today.id, "accepted")

    body = assert_error(response, 409, "conflict")
    assert "expired" in body["message"]
    assert read_api(recruiter_csrf, expiring_today.id).json()["status"] == "expired"
    # NFR12.20: the expiry was committed on its own, so the 409 did not roll it back.
    assert reloaded(expiring_today).status == "expired"
    [entry] = audit_entries("offer.expired")
    assert (entry.actor, entry.target_id, entry.details) == (recruiter, expiring_today.id, {})
    assert audit_entries("offer.responded") == []
