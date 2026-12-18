"""US6.7 One open offer per applicant: a Draft, Sent or Accepted offer blocks a second one
(409 open_offer_exists), a Declined, Expired or Withdrawn one does not, and both offer lists
are paged with at most 100 per page."""

import pytest

from core.tests.support import FROZEN_NOW, assert_error
from offers.tests.support import (
    CUTOFF,
    TODAY,
    application_offers_api,
    audit_entries,
    create_api,
    job_offers_api,
    job_with,
    make_offer,
    reloaded,
)


def _offer_count(application):
    return application.offers.count()


@pytest.mark.parametrize(
    "status",
    [
        pytest.param("draft", id="ac6_7_1_draft"),
        pytest.param("sent", id="ac6_7_2_sent"),
        pytest.param("accepted", id="ac6_7_3_accepted"),
    ],
)
def test_ac6_7_1_to_ac6_7_3_an_open_offer_blocks_a_second_one_with_409(
    recruiter, recruiter_csrf, applicant, status
):
    make_offer(applicant, recruiter, status)

    body = assert_error(create_api(recruiter_csrf, applicant.id, 50000), 409, "open_offer_exists")

    assert body["message"] == "This applicant already has an open offer."
    assert _offer_count(applicant) == 1
    assert audit_entries("offer.created") == []


@pytest.mark.parametrize(
    "status",
    [pytest.param("declined", id="ac6_7_4_declined"), "expired", "withdrawn"],
)
def test_ac6_7_4_an_applicant_whose_only_offer_is_final_gets_a_new_offer(
    recruiter, recruiter_csrf, applicant, status
):
    make_offer(applicant, recruiter, status)

    response = create_api(recruiter_csrf, applicant.id, 50000)

    assert response.status_code == 201, response.content
    assert _offer_count(applicant) == 2


def test_br5_4_a_sent_offer_past_its_cutoff_does_not_block_a_new_offer(
    recruiter, recruiter_csrf, applicant, clock
):
    old = make_offer(applicant, recruiter, "sent", expires_on=TODAY)
    clock(CUTOFF)

    response = create_api(recruiter_csrf, applicant.id, 50000)

    assert response.status_code == 201, response.content
    assert reloaded(old).status == "expired"
    assert len(audit_entries("offer.expired")) == 1


def _many_offers(application, recruiter, count):
    from offers.models import Offer

    Offer.objects.bulk_create(
        Offer(
            application=application,
            salary=50000,
            employment_type="permanent",
            snapshot_differs=False,
            status="declined",
            created_by=recruiter,
            created_at=FROZEN_NOW,
        )
        for _ in range(count)
    )


@pytest.fixture
def lists(recruiter_csrf, applicant, open_job):
    """Both offer lists, read with the same paging parameters."""
    return {
        "application": lambda **params: application_offers_api(
            recruiter_csrf, applicant.id, **params
        ),
        "job": lambda **params: job_offers_api(recruiter_csrf, job=open_job.id, **params),
    }


@pytest.mark.parametrize("which", ["application", "job"])
def test_ac6_7_6_more_offers_than_one_page_are_paged_at_most_100_per_page(
    recruiter, applicant, lists, which
):
    _many_offers(applicant, recruiter, 101)

    first = lists[which](page_size=100).json()
    second = lists[which](page_size=100, page=2).json()

    assert (first["count"], first["page_size"], len(first["results"])) == (101, 100, 100)
    assert (second["page"], len(second["results"])) == (2, 1)
    ids = [row["id"] for row in first["results"] + second["results"]]
    assert len(set(ids)) == 101
    assert len(lists[which]().json()["results"]) == 20


@pytest.mark.parametrize("which", ["application", "job"])
@pytest.mark.parametrize("page_size", [0, 101, "many"])
def test_ac6_7_6_a_page_size_outside_1_to_100_answers_422_naming_page_size(lists, which, page_size):
    assert_error(lists[which](page_size=page_size), 422, "validation_error", "page_size")


def test_the_job_offers_list_shows_only_that_jobs_offers_and_filters_by_status(
    recruiter, recruiter_csrf, applicant, open_job, offer_ready
):
    sent = make_offer(applicant, recruiter, "sent")
    other_job = job_with(1, title="QA Engineer")
    make_offer(offer_ready(other_job), recruiter, "sent")

    rows = job_offers_api(recruiter_csrf, job=open_job.id).json()["results"]
    assert [row["id"] for row in rows] == [sent.id]
    assert job_offers_api(recruiter_csrf, job=open_job.id, status="draft").json()["count"] == 0
    assert job_offers_api(recruiter_csrf, status="sent").json()["count"] == 2


def test_the_status_filter_follows_the_expired_view(
    recruiter, recruiter_csrf, applicant, open_job, clock
):
    offer = make_offer(applicant, recruiter, "sent", expires_on=TODAY)
    clock(CUTOFF)

    expired = job_offers_api(recruiter_csrf, job=open_job.id, status="expired").json()
    still_sent = job_offers_api(recruiter_csrf, job=open_job.id, status="sent").json()

    assert [row["id"] for row in expired["results"]] == [offer.id]
    assert still_sent["count"] == 0


@pytest.mark.parametrize(("name", "value"), [("job", "abc"), ("job", 0), ("status", "open")])
def test_nfr1_13_a_bad_job_or_status_filter_answers_422_naming_it(recruiter_csrf, name, value):
    assert_error(job_offers_api(recruiter_csrf, **{name: value}), 422, "validation_error", name)
