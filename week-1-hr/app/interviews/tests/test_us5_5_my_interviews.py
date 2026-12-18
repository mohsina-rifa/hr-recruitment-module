"""US5.5 See and complete my interviews: own interviews only, completion at or after the end
with a required note, and the My interviews page.

AC5.5.8 (360 px and keyboard) and AC5.5.12 (a 500 while loading) are tested in the browser
tests and with Vitest."""

import pytest

from applications.tests.support import make_application, move_api
from core.tests.support import assert_error
from interviews.tests.support import (
    ELEVEN,
    TEN,
    audit_entries,
    complete_api,
    dhaka,
    make_interview,
    reloaded,
    utc_text,
)


@pytest.fixture
def booked(at_interview, interviewer):
    """Farhana's Scheduled interview, Monday 15 June 10:00-11:00 Dhaka."""
    return make_interview(at_interview, interviewer, TEN, ELEVEN)


def test_ac5_5_1_farhana_sees_only_her_two_interviews_in_dhaka_time(
    interviewer_csrf, interviewer, second_interviewer, open_job
):
    mine = [
        make_interview(make_application(open_job, "interview"), interviewer, TEN, ELEVEN),
        make_interview(
            make_application(open_job, "interview"),
            interviewer,
            dhaka(2026, 6, 16, 14),
            dhaka(2026, 6, 16, 15),
        ),
    ]
    theirs = make_interview(
        make_application(open_job, "interview"), second_interviewer, TEN, ELEVEN
    )

    body = interviewer_csrf.get("/api/v1/my/interviews").json()
    page = interviewer_csrf.get("/my/interviews").content.decode()

    assert [row["id"] for row in body["results"]] == [interview.id for interview in mine]
    assert body["count"] == 2
    assert body["results"][0]["starts_at"] == "2026-06-15T04:00:00Z"
    assert "15 Jun 2026, 10:00 to 11:00 (Dhaka time)" in page
    assert "16 Jun 2026, 14:00 to 15:00 (Dhaka time)" in page
    assert theirs.application.full_name not in page


def test_ac5_5_1_my_interview_detail_answers_with_the_interview(interviewer_csrf, booked):
    response = interviewer_csrf.get(f"/api/v1/my/interviews/{booked.id}")

    assert response.status_code == 200
    assert response.json()["id"] == booked.id


def test_ac5_5_2_another_interviewers_interview_answers_404_like_a_missing_one(
    second_interviewer_csrf, booked
):
    assert_error(
        second_interviewer_csrf.get(f"/api/v1/my/interviews/{booked.id}"), 404, "not_found"
    )
    assert_error(complete_api(second_interviewer_csrf, booked.id, "Done."), 404, "not_found")
    assert_error(second_interviewer_csrf.get("/api/v1/my/interviews/999999"), 404, "not_found")
    assert reloaded(booked).status == "scheduled"


def test_ac5_5_3_completing_an_interview_ending_11_00_at_10_59_answers_409_and_it_stays_scheduled(
    interviewer_csrf, booked, clock
):
    clock(dhaka(2026, 6, 15, 10, 59))

    response = complete_api(interviewer_csrf, booked.id, "Strong answers on SQL.")

    assert_error(response, 409, "conflict")
    assert reloaded(booked).status == "scheduled"
    assert audit_entries("interview.completed") == []


def test_ac5_5_4_completing_at_11_00_with_a_note_marks_it_completed(
    interviewer, interviewer_csrf, booked, clock
):
    now = clock(ELEVEN)

    response = complete_api(interviewer_csrf, booked.id, "  ভালো উত্তর দিয়েছেন।  ")

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "completed"
    booked = reloaded(booked)
    assert (booked.status, booked.note, booked.completed_at) == (
        "completed",
        "ভালো উত্তর দিয়েছেন।",
        now,
    )
    [entry] = audit_entries("interview.completed")
    assert (entry.actor_id, entry.target_id, entry.details) == (interviewer.id, booked.id, {})


def test_ac5_5_5_a_note_of_1001_characters_answers_422_naming_note(interviewer_csrf, booked, clock):
    clock(ELEVEN)

    response = complete_api(interviewer_csrf, booked.id, "ন" * 1001)

    assert_error(response, 422, "validation_error", "note")
    assert reloaded(booked).status == "scheduled"


def test_ac5_5_5_a_note_of_1000_characters_is_accepted(interviewer_csrf, booked, clock):
    clock(ELEVEN)

    assert complete_api(interviewer_csrf, booked.id, "ন" * 1000).status_code == 200


@pytest.mark.parametrize("note", ["", "   ", None, "missing"])
def test_br4_3_an_empty_spaces_only_or_missing_note_answers_422_naming_note(
    interviewer_csrf, booked, clock, note
):
    clock(ELEVEN)
    sent = () if note == "missing" else (note,)

    response = complete_api(interviewer_csrf, booked.id, *sent)

    assert_error(response, 422, "validation_error", "note")
    assert reloaded(booked).status == "scheduled"


@pytest.mark.parametrize("status", ["cancelled", "completed"])
def test_ac5_5_6_completing_a_cancelled_or_completed_interview_answers_409(
    interviewer_csrf, at_interview, interviewer, clock, status
):
    interview = make_interview(at_interview, interviewer, TEN, ELEVEN, status=status)
    clock(ELEVEN)

    assert_error(complete_api(interviewer_csrf, interview.id, "Done."), 409, "conflict")
    assert reloaded(interview).status == status


def test_ac5_5_7_farhana_calling_a_pipeline_move_answers_403(interviewer_csrf, at_interview):
    response = move_api(interviewer_csrf, at_interview.id, "offer", version=1)

    assert_error(response, 403, "forbidden")
    assert reloaded(at_interview).step == "interview"


def test_ac5_5_9_with_no_interviews_my_interviews_shows_the_empty_state(interviewer_csrf, db):
    page = interviewer_csrf.get("/my/interviews").content.decode()

    assert "You have no interviews yet." in page


def test_ac5_5_10_more_of_her_interviews_than_one_page_are_paged_with_the_total_count(
    interviewer_csrf, interviewer, open_job
):
    for number in range(23):
        start = dhaka(2026, 6, 15 + number // 8, 8 + number % 8)
        make_interview(
            make_application(open_job, "interview"), interviewer, start, start.replace(minute=30)
        )

    first = interviewer_csrf.get("/api/v1/my/interviews").json()
    second = interviewer_csrf.get("/api/v1/my/interviews", {"page": 2}).json()
    page = interviewer_csrf.get("/my/interviews").content.decode()

    assert (first["count"], len(first["results"]), len(second["results"])) == (23, 20, 3)
    assert "23 interviews" in page
    assert "?page=2" in page


@pytest.mark.parametrize("page_size", ["101", "0"])
def test_ac5_5_11_a_page_size_of_101_or_0_answers_422_naming_page_size(
    interviewer_csrf, db, page_size
):
    response = interviewer_csrf.get("/api/v1/my/interviews", {"page_size": page_size})

    assert_error(response, 422, "validation_error", "page_size")


def test_ac5_5_11_a_page_size_of_101_on_the_page_answers_422_with_a_message(interviewer_csrf, db):
    response = interviewer_csrf.get("/my/interviews", {"page_size": "101"})

    assert response.status_code == 422
    assert "page is not valid" in response.content.decode()


def test_br6_2_my_interviews_lists_scheduled_soonest_first_then_the_others_newest_first(
    interviewer_csrf, interviewer, open_job
):
    def booking(day, status):
        start = dhaka(2026, 6, day, 10)
        return make_interview(
            make_application(open_job, "interview"),
            interviewer,
            start,
            start.replace(hour=11),
            status,
        )

    late_open = booking(17, "scheduled")
    old_done = booking(8, "completed")
    soon_open = booking(16, "scheduled")
    new_cancelled = booking(11, "cancelled")

    rows = interviewer_csrf.get("/api/v1/my/interviews").json()["results"]
    page = interviewer_csrf.get("/my/interviews").content.decode()

    assert [row["id"] for row in rows] == [
        soon_open.id,
        late_open.id,
        new_cancelled.id,
        old_done.id,
    ]
    shown = [page.index(f"{day} Jun 2026, 10:00") for day in (16, 17, 11, 8)]
    assert shown == sorted(shown)


def test_a_recruiter_calling_my_interviews_answers_403(recruiter_csrf, booked):
    assert_error(recruiter_csrf.get("/api/v1/my/interviews"), 403, "forbidden")
    assert_error(recruiter_csrf.get(f"/api/v1/my/interviews/{booked.id}"), 403, "forbidden")
    assert recruiter_csrf.get("/my/interviews").status_code == 403


def test_complete_answers_401_then_403_then_csrf_failed_in_that_order(
    api_client, recruiter_csrf, interviewer_csrf, booked, clock
):
    clock(ELEVEN)

    assert_error(complete_api(api_client, booked.id, "Done.", csrf=False), 401, "not_authenticated")
    # A recruiter is refused for the role, with or without a token.
    assert_error(complete_api(recruiter_csrf, booked.id, "Done.", csrf=False), 403, "forbidden")
    assert_error(complete_api(recruiter_csrf, booked.id, "Done."), 403, "forbidden")
    assert_error(complete_api(interviewer_csrf, booked.id, "Done.", csrf=False), 403, "csrf_failed")
    assert reloaded(booked).status == "scheduled"


def test_my_interviews_page_sends_signed_out_visitors_to_sign_in(api_client, db):
    response = api_client.get("/my/interviews")

    assert response.status_code == 302
    assert response["Location"].startswith("/login")


def test_my_interviews_page_shows_a_heading_and_a_sign_out_button(interviewer_csrf, db):
    page = interviewer_csrf.get("/my/interviews").content.decode()

    assert "<h1" in page and "My interviews" in page
    assert "Sign out" in page


def test_nfr2_5_a_completed_interview_keeps_its_times_in_utc(interviewer_csrf, booked, clock):
    clock(ELEVEN)
    complete_api(interviewer_csrf, booked.id, "Done.")

    booked = reloaded(booked)
    assert (utc_text(booked.starts_at), utc_text(booked.completed_at)) == (
        "2026-06-15T04:00:00Z",
        "2026-06-15T05:00:00Z",
    )
