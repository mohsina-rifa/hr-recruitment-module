"""US5.1 Schedule an interview: the booking itself, who may book, the recruiter's list and its
paging, the interviewer list, and the answers for signed-out visitors and bad input."""

import pytest

from applications.tests.support import STEPS, make_application
from core.tests.support import assert_error
from interviews.tests.support import ELEVEN as MONDAY_11
from interviews.tests.support import TEN as MONDAY_10
from interviews.tests.support import (
    audit_entries,
    dhaka,
    make_interview,
    schedule_api,
    utc_text,
)


def _interview_count():
    from interviews.models import Interview

    return Interview.objects.count()


def test_ac5_1_1_scheduling_monday_15_june_10_00_to_11_00_dhaka_stores_04_00_to_05_00_utc(
    recruiter, recruiter_csrf, interviewer, at_interview
):
    from interviews.models import Interview

    response = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, MONDAY_10, MONDAY_11)

    assert response.status_code == 201, response.content
    body = response.json()
    assert body["status"] == "scheduled"
    assert (body["starts_at"], body["ends_at"]) == ("2026-06-15T04:00:00Z", "2026-06-15T05:00:00Z")
    assert body["interviewer"] == {"id": interviewer.id, "name": interviewer.full_name}
    assert body["application"]["id"] == at_interview.id
    stored = Interview.objects.get(pk=body["id"])
    assert (utc_text(stored.starts_at), utc_text(stored.ends_at)) == (
        "2026-06-15T04:00:00Z",
        "2026-06-15T05:00:00Z",
    )
    assert stored.applicant_key == at_interview.email_key
    [entry] = audit_entries("interview.scheduled")
    assert (entry.actor_id, entry.target_id) == (recruiter.id, stored.id)
    # Shown back in Dhaka time on the Interviews page.
    page = recruiter_csrf.get("/recruiter/interviews").content.decode()
    assert "15 Jun 2026, 10:00 to 11:00 (Dhaka time)" in page


def test_ac5_1_1_the_same_booking_sent_in_utc_is_the_same_interview(
    recruiter_csrf, interviewer, at_interview
):
    response = schedule_api(
        recruiter_csrf, at_interview.id, interviewer.id, "2026-06-15T04:00:00Z", "2026-06-15T05:00Z"
    )

    assert response.status_code == 201, response.content
    assert response.json()["starts_at"] == "2026-06-15T04:00:00Z"


@pytest.mark.parametrize("step", [step for step in STEPS if step != "interview"])
def test_ac5_1_2_scheduling_for_an_applicant_not_at_interview_answers_409_and_stores_nothing(
    recruiter_csrf, interviewer, open_job, step
):
    application = make_application(open_job, step)

    response = schedule_api(recruiter_csrf, application.id, interviewer.id, MONDAY_10, MONDAY_11)

    body = assert_error(response, 409, "conflict")
    assert "Interview step" in body["message"]
    assert _interview_count() == 0
    assert audit_entries("interview.scheduled") == []


@pytest.mark.parametrize("ends_at", [MONDAY_10, dhaka(2026, 6, 15, 9, 59)])
def test_ac5_1_3_an_end_equal_to_or_before_the_start_answers_422_naming_ends_at(
    recruiter_csrf, interviewer, at_interview, ends_at
):
    response = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, MONDAY_10, ends_at)

    body = assert_error(response, 422, "validation_error", "ends_at")
    assert set(body["fields"]) == {"ends_at"}
    assert _interview_count() == 0


@pytest.mark.parametrize("who", ["recruiter", "unknown", "inactive_interviewer"])
def test_ac5_1_4_a_user_who_is_not_an_interviewer_answers_422_naming_interviewer(
    recruiter, recruiter_csrf, interviewer, at_interview, who
):
    chosen = {"recruiter": recruiter.id, "unknown": 999999, "inactive_interviewer": interviewer.id}
    if who == "inactive_interviewer":
        interviewer.is_active = False
        interviewer.save(update_fields=["is_active"])

    response = schedule_api(recruiter_csrf, at_interview.id, chosen[who], MONDAY_10, MONDAY_11)

    assert_error(response, 422, "validation_error", "interviewer")
    assert _interview_count() == 0


@pytest.mark.parametrize("csrf", [True, False])
def test_ac5_1_5_an_interviewer_calling_the_schedule_endpoint_answers_403(
    interviewer_csrf, interviewer, at_interview, csrf
):
    response = schedule_api(
        interviewer_csrf, at_interview.id, interviewer.id, MONDAY_10, MONDAY_11, csrf=csrf
    )

    assert_error(response, 403, "forbidden")
    assert _interview_count() == 0


def test_ac5_1_5_an_interviewer_listing_all_interviews_answers_403(interviewer_csrf, db):
    assert_error(interviewer_csrf.get("/api/v1/interviews"), 403, "forbidden")


def _many_interviews(open_job, interviewer, count):
    """`count` interviews for one interviewer, each in its own half hour so none overlap."""
    for number in range(count):
        application = make_application(open_job, "interview")
        start = dhaka(2026, 6, 15 + number // 8, 8 + number % 8)
        make_interview(application, interviewer, start, start.replace(minute=30))


def test_ac5_1_6_more_interviews_than_one_page_are_paged_with_the_total_count(
    recruiter_csrf, open_job, interviewer, second_interviewer
):
    _many_interviews(open_job, interviewer, 13)
    _many_interviews(open_job, second_interviewer, 12)

    first = recruiter_csrf.get("/api/v1/interviews").json()
    second = recruiter_csrf.get("/api/v1/interviews", {"page": 2}).json()

    assert (first["count"], first["page"], first["page_size"]) == (25, 1, 20)
    assert (len(first["results"]), len(second["results"])) == (20, 5)
    seen = {row["id"] for row in first["results"]} | {row["id"] for row in second["results"]}
    assert len(seen) == 25


@pytest.mark.parametrize("page_size", ["101", "0", "many"])
def test_ac5_1_7_a_page_size_of_101_or_0_answers_422_naming_page_size(
    recruiter_csrf, db, page_size
):
    response = recruiter_csrf.get("/api/v1/interviews", {"page_size": page_size})

    assert_error(response, 422, "validation_error", "page_size")


def test_a_page_past_the_end_of_the_interviews_list_falls_back_to_page_1(
    recruiter_csrf, at_interview, interviewer
):
    make_interview(at_interview, interviewer, MONDAY_10, MONDAY_11)

    body = recruiter_csrf.get("/api/v1/interviews", {"page": 9}).json()

    assert (body["page"], body["count"], len(body["results"])) == (1, 1, 1)


def test_the_interviews_list_filters_by_status_and_interviewer(
    recruiter_csrf, open_job, interviewer, second_interviewer
):
    mine = make_interview(
        make_application(open_job, "interview"), interviewer, MONDAY_10, MONDAY_11
    )
    make_interview(
        make_application(open_job, "interview"), second_interviewer, MONDAY_10, MONDAY_11
    )
    make_interview(
        make_application(open_job, "interview"),
        interviewer,
        dhaka(2026, 6, 16, 10),
        dhaka(2026, 6, 16, 11),
        status="cancelled",
    )

    body = recruiter_csrf.get(
        "/api/v1/interviews", {"status": "scheduled", "interviewer": interviewer.id}
    ).json()

    assert [row["id"] for row in body["results"]] == [mine.id]


@pytest.mark.parametrize(
    ("params", "field"),
    [({"status": "finished"}, "status"), ({"interviewer": "farhana"}, "interviewer")],
)
def test_a_bad_status_or_interviewer_filter_answers_422_naming_it(
    recruiter_csrf, db, params, field
):
    assert_error(recruiter_csrf.get("/api/v1/interviews", params), 422, "validation_error", field)


SIGNED_OUT_CALLS = [
    ("get", "/api/v1/interviews"),
    ("post", "/api/v1/interviews"),
    ("patch", "/api/v1/interviews/1"),
    ("post", "/api/v1/interviews/1/cancel"),
    ("get", "/api/v1/my/interviews"),
    ("get", "/api/v1/my/interviews/1"),
    ("post", "/api/v1/my/interviews/1/complete"),
    ("get", "/api/v1/users?role=interviewer"),
]


@pytest.mark.parametrize(("method", "path"), SIGNED_OUT_CALLS)
def test_every_interview_endpoint_answers_401_when_signed_out(api_client, db, method, path):
    response = getattr(api_client, method)(path, {}, format="json")

    assert_error(response, 401, "not_authenticated")


def test_scheduling_for_an_unknown_application_answers_404(recruiter_csrf, interviewer):
    response = schedule_api(recruiter_csrf, 999999, interviewer.id, MONDAY_10, MONDAY_11)

    assert_error(response, 404, "not_found")


@pytest.mark.parametrize("field", ["starts_at", "ends_at"])
def test_a_time_without_its_offset_answers_422_naming_that_field(
    recruiter_csrf, interviewer, at_interview, field
):
    times = {"starts_at": MONDAY_10.isoformat(), "ends_at": MONDAY_11.isoformat()}
    times[field] = "2026-06-15T10:30:00"

    response = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, **times)

    assert_error(response, 422, "validation_error", field)
    assert _interview_count() == 0


def test_every_missing_schedule_field_is_named_in_one_answer(recruiter_csrf, db):
    body = assert_error(schedule_api(recruiter_csrf), 422, "validation_error")

    assert set(body["fields"]) == {"application", "interviewer", "starts_at", "ends_at"}


def test_a_schedule_without_a_csrf_token_answers_403_csrf_failed_and_stores_nothing(
    recruiter_csrf, interviewer, at_interview
):
    response = schedule_api(
        recruiter_csrf, at_interview.id, interviewer.id, MONDAY_10, MONDAY_11, csrf=False
    )

    assert_error(response, 403, "csrf_failed")
    assert _interview_count() == 0


def test_br1_6_the_interviewer_list_gives_id_and_name_only_ordered_by_name(
    recruiter_csrf, recruiter, interviewer, second_interviewer
):
    from accounts.models import User

    User.objects.create(
        email="gone@acme.example", full_name="Aaron Gone", role="interviewer", is_active=False
    )

    response = recruiter_csrf.get("/api/v1/users", {"role": "interviewer"})

    assert response.status_code == 200, response.content
    rows = response.json()["results"]
    assert rows == sorted(
        [
            {"id": interviewer.id, "name": interviewer.full_name},
            {"id": second_interviewer.id, "name": second_interviewer.full_name},
        ],
        key=lambda row: row["name"],
    )
    assert "acme.example" not in response.content.decode()


@pytest.mark.parametrize("params", [{}, {"role": "recruiter"}, {"role": ""}])
def test_br1_6_a_missing_or_unknown_role_answers_422_naming_role(recruiter_csrf, db, params):
    assert_error(recruiter_csrf.get("/api/v1/users", params), 422, "validation_error", "role")


def test_br1_6_an_interviewer_listing_the_interviewers_answers_403(interviewer_csrf):
    response = interviewer_csrf.get("/api/v1/users", {"role": "interviewer"})

    assert_error(response, 403, "forbidden")
