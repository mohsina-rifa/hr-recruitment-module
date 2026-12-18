"""US5.4 Reschedule or cancel an interview, and the recruiter's Interviews page.

AC5.4.12 (loading) and AC5.4.13 (a 500 while loading) are screen states, tested with Vitest
and in the browser tests."""

import pytest
from django.db.models import ProtectedError

from applications.tests.support import make_application
from core.tests.support import assert_error
from interviews.tests.support import (
    ELEVEN,
    ELEVEN_30,
    TEN,
    TEN_30,
    TWELVE,
    audit_entries,
    cancel_api,
    dhaka,
    make_interview,
    reloaded,
    reschedule_api,
    utc_text,
)


@pytest.fixture
def booked(at_interview, interviewer):
    """Farhana's Scheduled interview, Monday 15 June 10:00-11:00 Dhaka."""
    return make_interview(at_interview, interviewer, TEN, ELEVEN)


def _times(interview):
    interview = reloaded(interview)
    return utc_text(interview.starts_at), utc_text(interview.ends_at), interview.interviewer_id


def test_ac5_4_1_moving_a_scheduled_interview_to_a_free_working_day_slot_updates_and_audits_it(
    recruiter, recruiter_csrf, booked, interviewer
):
    tuesday_14, tuesday_15 = dhaka(2026, 6, 16, 14), dhaka(2026, 6, 16, 15)

    response = reschedule_api(recruiter_csrf, booked.id, starts_at=tuesday_14, ends_at=tuesday_15)

    assert response.status_code == 200, response.content
    assert (response.json()["starts_at"], response.json()["status"]) == (
        "2026-06-16T08:00:00Z",
        "scheduled",
    )
    assert _times(booked) == ("2026-06-16T08:00:00Z", "2026-06-16T09:00:00Z", interviewer.id)
    [entry] = audit_entries("interview.rescheduled")
    assert (entry.actor_id, entry.target_id) == (recruiter.id, booked.id)
    assert entry.details == {
        "before": {
            "starts_at": "2026-06-15T04:00:00Z",
            "ends_at": "2026-06-15T05:00:00Z",
            "interviewer_id": interviewer.id,
        },
        "after": {
            "starts_at": "2026-06-16T08:00:00Z",
            "ends_at": "2026-06-16T09:00:00Z",
            "interviewer_id": interviewer.id,
        },
    }


def test_ac5_4_2_rescheduling_into_the_same_interviewers_next_slot_answers_409_and_keeps_10_to_11(
    recruiter_csrf, booked, interviewer, open_job
):
    make_interview(make_application(open_job, "interview"), interviewer, ELEVEN, TWELVE)

    response = reschedule_api(recruiter_csrf, booked.id, starts_at=TEN_30, ends_at=ELEVEN_30)

    assert_error(response, 409, "interviewer_clash")
    assert _times(booked) == ("2026-06-15T04:00:00Z", "2026-06-15T05:00:00Z", interviewer.id)


def test_ac5_4_3_rescheduling_10_to_11_into_10_30_to_11_30_ignores_its_own_old_slot(
    recruiter_csrf, booked
):
    response = reschedule_api(recruiter_csrf, booked.id, starts_at=TEN_30, ends_at=ELEVEN_30)

    assert response.status_code == 200, response.content
    assert _times(booked)[:2] == ("2026-06-15T04:30:00Z", "2026-06-15T05:30:00Z")


def test_ac5_4_4_a_reschedule_to_friday_10_to_11_answers_422_naming_starts_at_and_keeps_the_times(
    recruiter_csrf, booked, interviewer
):
    response = reschedule_api(
        recruiter_csrf, booked.id, starts_at=dhaka(2026, 6, 19, 10), ends_at=dhaka(2026, 6, 19, 11)
    )

    assert_error(response, 422, "validation_error", "starts_at")
    assert _times(booked) == ("2026-06-15T04:00:00Z", "2026-06-15T05:00:00Z", interviewer.id)


def test_ac5_4_5_a_reschedule_to_a_busy_interviewer_answers_409_and_keeps_the_original(
    recruiter_csrf, booked, interviewer, second_interviewer, open_job
):
    make_interview(make_application(open_job, "interview"), second_interviewer, TEN_30, ELEVEN_30)

    response = reschedule_api(recruiter_csrf, booked.id, interviewer=second_interviewer.id)

    assert_error(response, 409, "interviewer_clash")
    assert _times(booked)[2] == interviewer.id


def test_a_reschedule_of_only_the_interviewer_is_checked_against_the_stored_times(
    recruiter_csrf, booked, second_interviewer
):
    response = reschedule_api(recruiter_csrf, booked.id, interviewer=second_interviewer.id)

    assert response.status_code == 200, response.content
    assert _times(booked) == (
        "2026-06-15T04:00:00Z",
        "2026-06-15T05:00:00Z",
        second_interviewer.id,
    )


def test_a_reschedule_of_only_the_end_is_merged_with_the_stored_start(recruiter_csrf, booked):
    response = reschedule_api(recruiter_csrf, booked.id, ends_at=dhaka(2026, 6, 15, 9))

    assert_error(response, 422, "validation_error", "ends_at")


def test_a_reschedule_to_a_user_who_is_not_an_interviewer_answers_422_naming_interviewer(
    recruiter_csrf, booked, recruiter
):
    response = reschedule_api(recruiter_csrf, booked.id, interviewer=recruiter.id)

    assert_error(response, 422, "validation_error", "interviewer")


def test_br3_5_an_empty_reschedule_answers_422_and_changes_nothing(recruiter_csrf, booked):
    body = assert_error(reschedule_api(recruiter_csrf, booked.id), 422, "validation_error")

    assert set(body["fields"]) == {"non_field_errors"}
    assert audit_entries("interview.rescheduled") == []


def test_br1_2_a_reschedule_after_the_applicant_left_interview_answers_409(
    recruiter_csrf, booked, at_interview
):
    at_interview.step = "screening"
    at_interview.save(update_fields=["step"])

    response = reschedule_api(recruiter_csrf, booked.id, starts_at=TEN_30, ends_at=ELEVEN_30)

    assert_error(response, 409, "conflict")
    assert _times(booked)[0] == "2026-06-15T04:00:00Z"


def test_nfr12_14_a_failed_reschedule_writes_no_audit_entry(
    recruiter_csrf, booked, interviewer, open_job
):
    make_interview(make_application(open_job, "interview"), interviewer, ELEVEN, TWELVE)

    reschedule_api(recruiter_csrf, booked.id, starts_at=TEN_30, ends_at=ELEVEN_30)
    reschedule_api(recruiter_csrf, booked.id, starts_at=dhaka(2026, 6, 19, 10))

    assert audit_entries("interview.rescheduled") == []


def test_ac5_4_6_cancelling_without_a_reason_cancels_the_interview(
    recruiter, recruiter_csrf, booked, frozen_now
):
    response = cancel_api(recruiter_csrf, booked.id)

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "cancelled"
    booked = reloaded(booked)
    assert (booked.status, booked.cancel_reason, booked.cancelled_at) == (
        "cancelled",
        "",
        frozen_now,
    )
    [entry] = audit_entries("interview.cancelled")
    assert (entry.actor_id, entry.details) == (recruiter.id, {"by_pipeline": False})


def test_ac5_4_7_cancelling_with_a_reason_records_it_in_the_audit_trail(recruiter_csrf, booked):
    reason = "  প্রার্থী অসুস্থ, তাই সাক্ষাৎকার বাতিল।  "

    response = cancel_api(recruiter_csrf, booked.id, reason)

    assert response.status_code == 200, response.content
    assert reloaded(booked).cancel_reason == reason.strip()
    [entry] = audit_entries("interview.cancelled")
    assert entry.details == {"reason": reason.strip(), "by_pipeline": False}


def test_ac5_4_8_a_cancel_reason_of_501_characters_answers_422_naming_reason(
    recruiter_csrf, booked
):
    response = cancel_api(recruiter_csrf, booked.id, "ক" * 501)

    assert_error(response, 422, "validation_error", "reason")
    assert reloaded(booked).status == "scheduled"


def test_ac5_4_8_a_cancel_reason_of_500_characters_is_accepted(recruiter_csrf, booked):
    assert cancel_api(recruiter_csrf, booked.id, "ক" * 500).status_code == 200


@pytest.mark.parametrize("csrf", [True, False])
def test_ac5_4_9_an_interviewer_cancelling_or_rescheduling_answers_403(
    interviewer_csrf, booked, csrf
):
    assert_error(cancel_api(interviewer_csrf, booked.id, csrf=csrf), 403, "forbidden")
    assert_error(
        reschedule_api(interviewer_csrf, booked.id, starts_at=TEN_30, ends_at=ELEVEN_30, csrf=csrf),
        403,
        "forbidden",
    )
    assert reloaded(booked).status == "scheduled"


@pytest.mark.parametrize("status", ["completed", "cancelled"])
def test_ac5_4_10_a_completed_or_cancelled_interview_cannot_be_rescheduled_or_cancelled(
    recruiter_csrf, at_interview, interviewer, status
):
    interview = make_interview(at_interview, interviewer, TEN, ELEVEN, status=status)

    assert_error(
        reschedule_api(recruiter_csrf, interview.id, starts_at=TEN_30, ends_at=ELEVEN_30),
        409,
        "conflict",
    )
    assert_error(cancel_api(recruiter_csrf, interview.id), 409, "conflict")
    assert reloaded(interview).status == status


def test_a_cancel_without_a_csrf_token_answers_403_csrf_failed(recruiter_csrf, booked):
    assert_error(cancel_api(recruiter_csrf, booked.id, csrf=False), 403, "csrf_failed")
    assert_error(
        reschedule_api(recruiter_csrf, booked.id, starts_at=TEN_30, csrf=False), 403, "csrf_failed"
    )
    assert reloaded(booked).status == "scheduled"


def test_rescheduling_or_cancelling_an_unknown_interview_answers_404(recruiter_csrf, db):
    assert_error(reschedule_api(recruiter_csrf, 999999, starts_at=TEN_30), 404, "not_found")
    assert_error(cancel_api(recruiter_csrf, 999999), 404, "not_found")


def test_nfr12_16_delete_on_an_interview_answers_405_and_its_application_cannot_be_deleted(
    recruiter_csrf, booked, at_interview, interviewer
):
    token = recruiter_csrf.cookies["csrftoken"].value

    response = recruiter_csrf.delete(f"/api/v1/interviews/{booked.id}", HTTP_X_CSRFTOKEN=token)

    assert_error(response, 405, "method_not_allowed")
    with pytest.raises(ProtectedError):
        at_interview.delete()
    with pytest.raises(ProtectedError):
        interviewer.delete()
    assert reloaded(booked).status == "scheduled"


# The Interviews page (W6, BR6.1).


def test_the_interviews_page_lists_every_interview_in_dhaka_time_with_its_applicant(
    recruiter_csrf, booked
):
    response = recruiter_csrf.get("/recruiter/interviews")

    assert response.status_code == 200
    page = response.content.decode()
    assert "নুসরাত জাহান" in page
    assert "Backend Developer" in page
    assert "15 Jun 2026, 10:00 to 11:00 (Dhaka time)" in page
    assert 'id="interviews-data"' in page


def test_br6_1_the_list_puts_scheduled_soonest_first_then_the_others_newest_first(
    recruiter_csrf, open_job, interviewer
):
    def booking(day, status):
        application = make_application(open_job, "interview")
        start = dhaka(2026, 6, day, 10)
        return make_interview(application, interviewer, start, start.replace(hour=11), status)

    late_open = booking(17, "scheduled")
    old_done = booking(8, "completed")
    soon_open = booking(15, "scheduled")
    new_cancelled = booking(10, "cancelled")

    rows = recruiter_csrf.get("/api/v1/interviews").json()["results"]

    assert [row["id"] for row in rows] == [
        soon_open.id,
        late_open.id,
        new_cancelled.id,
        old_done.id,
    ]
    page = recruiter_csrf.get("/recruiter/interviews").content.decode()
    shown = [page.index(f"{day} Jun 2026, 10:00") for day in (15, 17, 10, 8)]
    assert shown == sorted(shown)


def test_the_page_keeps_its_filters_in_the_paging_links(recruiter_csrf, open_job, interviewer):
    for number in range(21):
        application = make_application(open_job, "interview")
        start = dhaka(2026, 6, 15 + number // 8, 8 + number % 8)
        make_interview(application, interviewer, start, start.replace(minute=30))

    page = recruiter_csrf.get("/recruiter/interviews", {"status": "scheduled"}).content.decode()

    assert "?status=scheduled&amp;page=2" in page


def test_a_bad_status_filter_on_the_page_answers_422_with_a_message(recruiter_csrf, db):
    response = recruiter_csrf.get("/recruiter/interviews", {"status": "finished"})

    assert response.status_code == 422
    assert "filters are not valid" in response.content.decode()


def test_ac5_4_11_with_no_interviews_the_page_says_there_are_none(recruiter_csrf, db):
    page = recruiter_csrf.get("/recruiter/interviews").content.decode()

    assert "No interviews match these filters." in page


def test_the_interviews_page_sends_signed_out_visitors_to_sign_in_and_refuses_interviewers(
    api_client, interviewer_csrf, db
):
    response = api_client.get("/recruiter/interviews")

    assert response.status_code == 302
    assert response["Location"].startswith("/login")
    assert interviewer_csrf.get("/recruiter/interviews").status_code == 403


def test_the_recruiter_header_links_to_the_interviews_page(recruiter_csrf, db):
    page = recruiter_csrf.get("/recruiter/").content.decode()

    assert 'href="/recruiter/interviews"' in page
