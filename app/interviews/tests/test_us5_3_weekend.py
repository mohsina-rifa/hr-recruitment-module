"""US5.3 No interviews on Friday or Saturday, judged in Dhaka time. June 2026: Thursday 18,
Friday 19, Saturday 20, Sunday 21. Each refusal names its field and stores nothing."""

import pytest

from core.tests.support import assert_error
from interviews.tests.support import dhaka, schedule_api


def _interview_count():
    from interviews.models import Interview

    return Interview.objects.count()


def _refused(response, field):
    body = assert_error(response, 422, "validation_error", field)
    assert set(body["fields"]) == {field}
    assert "Friday or Saturday" in body["fields"][field][0]
    assert _interview_count() == 0


def _book(client, application, interviewer, starts_at, ends_at):
    return schedule_api(client, application.id, interviewer.id, starts_at, ends_at)


def test_ac5_3_1_thursday_23_30_to_friday_00_30_dhaka_answers_422_naming_ends_at(
    recruiter_csrf, interviewer, at_interview
):
    response = _book(
        recruiter_csrf,
        at_interview,
        interviewer,
        dhaka(2026, 6, 18, 23, 30),
        dhaka(2026, 6, 19, 0, 30),
    )

    _refused(response, "ends_at")


def test_ac5_3_2_sunday_10_00_to_11_00_is_accepted(recruiter_csrf, interviewer, at_interview):
    response = _book(
        recruiter_csrf, at_interview, interviewer, dhaka(2026, 6, 21, 10), dhaka(2026, 6, 21, 11)
    )

    assert response.status_code == 201, response.content


def test_ac5_3_3_saturday_23_00_to_23_59_dhaka_saturday_17_00_utc_answers_422_naming_starts_at(
    recruiter_csrf, interviewer, at_interview
):
    response = schedule_api(
        recruiter_csrf, at_interview.id, interviewer.id, "2026-06-20T17:00:00Z", "2026-06-20T17:59Z"
    )

    _refused(response, "starts_at")


def test_ac5_3_4_thursday_22_00_to_23_59_is_accepted(recruiter_csrf, interviewer, at_interview):
    response = _book(
        recruiter_csrf,
        at_interview,
        interviewer,
        dhaka(2026, 6, 18, 22),
        dhaka(2026, 6, 18, 23, 59),
    )

    assert response.status_code == 201, response.content


def test_ac5_3_5_friday_10_00_to_11_00_answers_422_naming_starts_at(
    recruiter_csrf, interviewer, at_interview
):
    response = _book(
        recruiter_csrf, at_interview, interviewer, dhaka(2026, 6, 19, 10), dhaka(2026, 6, 19, 11)
    )

    _refused(response, "starts_at")


def test_ac5_3_6_thursday_23_00_to_friday_00_00_is_accepted_because_the_end_is_excluded(
    recruiter_csrf, interviewer, at_interview
):
    response = _book(
        recruiter_csrf, at_interview, interviewer, dhaka(2026, 6, 18, 23), dhaka(2026, 6, 19, 0)
    )

    assert response.status_code == 201, response.content
    assert response.json()["ends_at"] == "2026-06-18T18:00:00Z"


def test_ac5_3_7_saturday_23_30_to_sunday_00_30_answers_422_naming_starts_at(
    recruiter_csrf, interviewer, at_interview
):
    response = _book(
        recruiter_csrf,
        at_interview,
        interviewer,
        dhaka(2026, 6, 20, 23, 30),
        dhaka(2026, 6, 21, 0, 30),
    )

    _refused(response, "starts_at")


@pytest.mark.parametrize(
    ("starts_at", "ends_at", "field"),
    [
        # Friday 00:00 Dhaka is Thursday 18:00 UTC: the UTC date says Thursday, Dhaka says Friday.
        ("2026-06-18T18:00:00Z", "2026-06-18T19:00:00Z", "starts_at"),
        # One minute into Friday at the end.
        ("2026-06-18T17:00:00Z", "2026-06-18T18:01:00Z", "ends_at"),
        # Saturday 23:59 Dhaka.
        ("2026-06-20T17:59:00Z", "2026-06-20T18:30:00Z", "starts_at"),
        # Thursday evening to Sunday morning covers the whole weekend.
        ("2026-06-18T16:00:00Z", "2026-06-20T19:00:00Z", "ends_at"),
    ],
)
def test_the_boundaries_around_midnight_dhaka_are_refused_by_their_field(
    recruiter_csrf, interviewer, at_interview, starts_at, ends_at, field
):
    response = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, starts_at, ends_at)

    _refused(response, field)


@pytest.mark.parametrize(
    ("starts_at", "ends_at"),
    [
        # Thursday 23:59 Dhaka, whose UTC date is Thursday too.
        ("2026-06-18T17:00:00Z", "2026-06-18T17:59:00Z"),
        # Sunday 00:00 Dhaka is Saturday 18:00 UTC: the UTC date says Saturday, Dhaka says Sunday.
        ("2026-06-20T18:00:00Z", "2026-06-20T19:00:00Z"),
    ],
)
def test_the_working_day_side_of_midnight_dhaka_is_accepted(
    recruiter_csrf, interviewer, at_interview, starts_at, ends_at
):
    response = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, starts_at, ends_at)

    assert response.status_code == 201, response.content
