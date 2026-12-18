"""NFR7.15-NFR7.18: offer writes at the same moment, with real database connections in threads.
Every offer write takes the job lock first, so writes on one job run one after the other; the
`one_open_offer` index is the final judge of a second open offer."""

from datetime import date
from unittest import mock

import pytest
from django.db import IntegrityError

from applications.tests.support import staff_csrf_client
from core.errors import to_problem
from core.tests.support import assert_error, job_row_locked, send_together
from offers.tests.support import (
    counts_for,
    create_api,
    job_with,
    make_offer,
    reloaded,
    send_api,
)

pytestmark = pytest.mark.django_db(transaction=True)
LATER = date(2026, 6, 28)


def _clients(recruiter, count=2):
    return [staff_csrf_client(recruiter) for _ in range(count)]


@pytest.mark.parametrize("attempt", range(3))
def test_ac6_6_3_two_sends_for_the_last_opening_at_the_same_moment_send_exactly_one(
    recruiter, offer_ready, attempt
):
    job = job_with(1)
    drafts = [make_offer(offer_ready(job), recruiter, expires_on=LATER) for _ in range(2)]
    first, second = _clients(recruiter)

    responses = send_together(
        [lambda: send_api(first, drafts[0].id), lambda: send_api(second, drafts[1].id)]
    )

    assert sorted(response.status_code for response in responses) == [200, 409]
    loser = next(response for response in responses if response.status_code == 409)
    assert_error(loser, 409, "conflict")
    assert sorted(reloaded(draft).status for draft in drafts) == ["draft", "sent"]
    assert counts_for(job) == (0, 1)


@pytest.mark.parametrize("attempt", range(3))
def test_ac6_6_7_a_send_and_an_openings_decrease_at_the_same_moment_never_overfill_the_job(
    recruiter, offer_ready, attempt
):
    job = job_with(2, hired=1)
    draft = make_offer(offer_ready(job), recruiter, expires_on=LATER)
    sender, editor = _clients(recruiter)

    sent, edited = send_together(
        [
            lambda: send_api(sender, draft.id),
            lambda: editor.patch(
                f"/api/v1/jobs/{job.id}",
                {"openings": 1},
                format="json",
                HTTP_X_CSRFTOKEN=editor.cookies["csrftoken"].value,
            ),
        ]
    )

    # Whichever took the job lock first wins; the other is refused.
    assert sorted([sent.status_code, edited.status_code]) in ([200, 409], [200, 422])
    hired, reserved = counts_for(job)
    assert hired + reserved <= reloaded(job).openings


@pytest.mark.parametrize("attempt", range(3))
def test_ac6_7_5_two_creates_for_one_applicant_at_the_same_moment_leave_exactly_one_draft(
    recruiter, applicant, attempt
):
    first, second = _clients(recruiter)

    responses = send_together(
        [
            lambda: create_api(first, applicant.id, 50000),
            lambda: create_api(second, applicant.id, 50000),
        ]
    )

    assert sorted(response.status_code for response in responses) == [201, 409]
    loser = next(response for response in responses if response.status_code == 409)
    assert_error(loser, 409, "open_offer_exists")
    assert list(applicant.offers.values_list("status", flat=True)) == ["draft"]


def test_nfr7_18_the_one_open_offer_index_refuses_a_second_open_offer_inserted_directly(
    recruiter, applicant
):
    make_offer(applicant, recruiter)

    with pytest.raises(IntegrityError) as raised:
        make_offer(applicant, recruiter, "sent")

    problem = to_problem(raised.value)
    assert (problem.status, problem.code) == (409, "open_offer_exists")


def test_nfr7_18_a_create_that_misses_the_open_offer_check_is_stopped_by_the_index(
    recruiter, applicant
):
    make_offer(applicant, recruiter)
    client = staff_csrf_client(recruiter)

    with mock.patch("offers.selectors.has_open_offer", return_value=False):
        response = create_api(client, applicant.id, 50000)

    assert_error(response, 409, "open_offer_exists")
    assert applicant.offers.count() == 1


def test_nfr7_15_a_send_waiting_over_5_seconds_for_the_job_answers_409_try_again(
    recruiter, applicant
):
    from offers.tests.support import audit_entries

    draft = make_offer(applicant, recruiter, expires_on=LATER)
    client = staff_csrf_client(recruiter)

    with job_row_locked(applicant.job_id):
        response = send_api(client, draft.id)

    assert_error(response, 409, "try_again")
    assert reloaded(draft).status == "draft"
    assert audit_entries("offer.sent") == []
