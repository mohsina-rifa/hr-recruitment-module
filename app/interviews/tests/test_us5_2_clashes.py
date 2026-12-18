"""US5.2 No clashes for an interviewer or an applicant. The database exclusion constraints
decide, so these tests use the real constraints and, for the race, two real connections."""

import pytest

from applications.tests.support import make_application, staff_csrf_client
from core.tests.support import FROZEN_NOW, assert_error, send_together
from interviews.tests.support import (
    ELEVEN,
    ELEVEN_30,
    TEN,
    TEN_30,
    TWELVE,
    audit_entries,
    dhaka,
    make_interview,
    schedule_api,
)
from jobs.tests.factories import make_published_job


def _scheduled(interviewer=None):
    from interviews.models import Interview

    rows = Interview.objects.filter(status="scheduled")
    if interviewer is not None:
        rows = rows.filter(interviewer=interviewer)
    return rows.count()


def test_ac5_2_1_farhana_booked_10_to_11_can_be_booked_11_to_12_back_to_back(
    recruiter_csrf, interviewer, open_job, at_interview
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)
    other = make_application(open_job, "interview")

    response = schedule_api(recruiter_csrf, other.id, interviewer.id, ELEVEN, TWELVE)

    assert response.status_code == 201, response.content
    assert _scheduled(interviewer) == 2


def test_ac5_2_2_farhana_booked_10_to_11_booked_again_10_30_to_11_30_answers_409_naming_the_clash(
    recruiter_csrf, interviewer, open_job, at_interview
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)
    other = make_application(open_job, "interview")

    response = schedule_api(recruiter_csrf, other.id, interviewer.id, TEN_30, ELEVEN_30)

    body = assert_error(response, 409, "interviewer_clash")
    assert "interviewer" in body["message"]
    assert _scheduled(interviewer) == 1
    assert audit_entries("interview.scheduled") == []


@pytest.mark.parametrize(
    ("starts_at", "ends_at"),
    [(dhaka(2026, 6, 15, 9), dhaka(2026, 6, 15, 12)), (dhaka(2026, 6, 15, 10, 15), TEN_30)],
)
def test_an_interviewer_booking_that_surrounds_or_sits_inside_another_answers_409(
    recruiter_csrf, interviewer, open_job, at_interview, starts_at, ends_at
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)
    other = make_application(open_job, "interview")

    response = schedule_api(recruiter_csrf, other.id, interviewer.id, starts_at, ends_at)

    assert_error(response, 409, "interviewer_clash")


def test_ac5_2_3_the_same_applicant_booked_10_30_to_11_with_a_different_interviewer_answers_409(
    recruiter_csrf, interviewer, second_interviewer, at_interview
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)

    response = schedule_api(recruiter_csrf, at_interview.id, second_interviewer.id, TEN_30, ELEVEN)

    body = assert_error(response, 409, "applicant_clash")
    assert "applicant" in body["message"]
    assert _scheduled() == 1


def test_ac5_2_4_an_applicant_on_two_jobs_with_the_email_in_different_case_cannot_overlap(
    recruiter_csrf, interviewer, second_interviewer, open_job
):
    other_job = make_published_job(FROZEN_NOW, title="Data Analyst", deadline="2026-12-31")
    first = make_application(open_job, "interview", email="Nusrat.Jahan@Example.com")
    second = make_application(other_job, "interview", email="nusrat.jahan@example.com")
    assert schedule_api(recruiter_csrf, first.id, interviewer.id, TEN, ELEVEN).status_code == 201

    response = schedule_api(recruiter_csrf, second.id, second_interviewer.id, TEN_30, ELEVEN_30)

    assert_error(response, 409, "applicant_clash")
    assert _scheduled() == 1


def test_ac5_2_5_a_cancelled_interview_10_to_11_frees_the_slot_for_a_new_booking(
    recruiter_csrf, interviewer, open_job, at_interview
):
    make_interview(at_interview, interviewer, TEN, ELEVEN, status="cancelled", cancelled_at=TEN)
    other = make_application(open_job, "interview")

    response = schedule_api(recruiter_csrf, other.id, interviewer.id, TEN, ELEVEN)

    assert response.status_code == 201, response.content


def test_br2_1_a_completed_interview_keeps_its_slot(
    recruiter_csrf, interviewer, open_job, at_interview
):
    make_interview(
        at_interview, interviewer, TEN, ELEVEN, status="completed", completed_at=ELEVEN, note="Ok."
    )
    other = make_application(open_job, "interview")

    response = schedule_api(recruiter_csrf, other.id, interviewer.id, TEN_30, ELEVEN)

    assert_error(response, 409, "interviewer_clash")


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("clash", ["interviewer_clash", "applicant_clash"])
def test_ac5_2_6_two_clashing_bookings_at_the_same_moment_exactly_one_succeeds(
    recruiter, interviewer, second_interviewer, clash
):
    from interviews.models import Interview

    job = make_published_job(FROZEN_NOW, deadline="2026-12-31")
    first = make_application(job, "interview")
    if clash == "interviewer_clash":
        # Two applicants, the same interviewer.
        bookings = [(first, interviewer), (make_application(job, "interview"), interviewer)]
    else:
        # One applicant, two interviewers.
        bookings = [(first, interviewer), (first, second_interviewer)]
    clients = [staff_csrf_client(recruiter), staff_csrf_client(recruiter)]

    responses = send_together(
        [
            lambda index=index, booking=booking: schedule_api(
                clients[index], booking[0].id, booking[1].id, TEN, ELEVEN
            )
            for index, booking in enumerate(bookings)
        ]
    )

    assert sorted(response.status_code for response in responses) == [201, 409]
    loser = next(response for response in responses if response.status_code == 409)
    assert_error(loser, 409, clash)
    assert Interview.objects.count() == 1
    assert len(audit_entries("interview.scheduled")) == 1
