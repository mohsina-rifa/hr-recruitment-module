"""InterviewService beyond the API scenarios: the audit entries, the log lines, the real
cancel_scheduled and its rollback inside a move, the query counts, the constraints in the
migration and the database, the answer's fields, and markup shown as text on the pages."""

import json
import logging
from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings
from django.db import connection
from django.test.utils import CaptureQueriesContext

from applications.services import PipelineService
from applications.tests.support import event_count, make_application, move_api
from applications.tests.support import reloaded as reloaded_application
from audit import services as audit_services
from core.tests.support import FROZEN_NOW, log_lines
from interviews import services
from interviews.services import InterviewService, cancel_scheduled
from interviews.tests.support import (
    ELEVEN,
    ELEVEN_30,
    TEN,
    TEN_30,
    TWELVE,
    audit_entries,
    cancel_api,
    complete_api,
    dhaka,
    make_interview,
    reloaded,
    reschedule_api,
    schedule_api,
    utc_text,
)

BANGLA_NOTE = "প্রার্থী ভালো উত্তর দিয়েছেন।"
BANGLA_REASON = "প্রার্থী সময় বদলাতে বলেছেন।"
ANSWER_FIELDS = {
    "id",
    "application",
    "interviewer",
    "starts_at",
    "ends_at",
    "status",
    "note",
    "cancel_reason",
    "completed_at",
    "cancelled_at",
    "created_at",
}


def _book(recruiter, application, interviewer, starts_at=TEN, ends_at=ELEVEN):
    data = {
        "application": application.id,
        "interviewer": interviewer.id,
        "starts_at": starts_at.isoformat(),
        "ends_at": ends_at.isoformat(),
    }
    return InterviewService.schedule(recruiter, FROZEN_NOW, data)


# Audit entries: ids and times only (NFR6.12).


def test_nfr6_12_the_scheduled_entry_holds_the_slot_and_interviewer_id(
    recruiter, interviewer, at_interview
):
    interview = _book(recruiter, at_interview, interviewer)

    [entry] = audit_entries("interview.scheduled")
    assert (entry.actor, entry.target_type, entry.target_id) == (
        recruiter,
        "interview",
        interview.id,
    )
    assert entry.details == {
        "starts_at": utc_text(TEN),
        "ends_at": utc_text(ELEVEN),
        "interviewer_id": interviewer.id,
    }


def test_nfr6_12_the_rescheduled_entry_holds_before_and_after(
    recruiter, interviewer, second_interviewer, at_interview
):
    interview = _book(recruiter, at_interview, interviewer)

    InterviewService.reschedule(
        interview.id,
        recruiter,
        {
            "interviewer": second_interviewer.id,
            "starts_at": ELEVEN.isoformat(),
            "ends_at": TWELVE.isoformat(),
        },
    )

    [entry] = audit_entries("interview.rescheduled")
    assert entry.details == {
        "before": {
            "starts_at": utc_text(TEN),
            "ends_at": utc_text(ELEVEN),
            "interviewer_id": interviewer.id,
        },
        "after": {
            "starts_at": utc_text(ELEVEN),
            "ends_at": utc_text(TWELVE),
            "interviewer_id": second_interviewer.id,
        },
    }


def test_nfr6_12_the_cancelled_entry_holds_the_reason_and_by_pipeline_false(
    recruiter, interviewer, at_interview
):
    interview = _book(recruiter, at_interview, interviewer)

    InterviewService.cancel(interview.id, recruiter, FROZEN_NOW, {"reason": BANGLA_REASON})

    [entry] = audit_entries("interview.cancelled")
    assert entry.actor == recruiter
    assert entry.details == {"reason": BANGLA_REASON, "by_pipeline": False}
    assert reloaded(interview).cancelled_at == FROZEN_NOW


def test_nfr6_12_the_completed_entry_keeps_the_note_out_of_the_audit(
    recruiter, interviewer, at_interview
):
    interview = _book(recruiter, at_interview, interviewer)

    InterviewService.complete(interview.id, interviewer, ELEVEN, {"note": BANGLA_NOTE})

    [entry] = audit_entries("interview.completed")
    assert (entry.actor, entry.details) == (interviewer, {})
    assert (reloaded(interview).note, reloaded(interview).completed_at) == (BANGLA_NOTE, ELEVEN)


# Log lines: ids and the result only (NFR6.11).


def test_nfr6_11_log_lines_carry_ids_and_results_but_no_names_emails_notes_or_reasons(
    recruiter_csrf, interviewer_csrf, recruiter, interviewer, open_job, clock, caplog
):
    application = make_application(
        open_job, "interview", full_name="নুসরাত জাহান", email="nusrat.log@example.com"
    )
    clock(ELEVEN)

    with caplog.at_level(logging.INFO, logger="interviews.service"):
        interview_id = schedule_api(
            recruiter_csrf, application.id, interviewer.id, TEN, ELEVEN
        ).json()["id"]
        schedule_api(recruiter_csrf, application.id, interviewer.id, TEN_30, ELEVEN_30)
        reschedule_api(recruiter_csrf, interview_id, ends_at=TEN)
        complete_api(interviewer_csrf, interview_id, BANGLA_NOTE)
        cancel_api(recruiter_csrf, interview_id, BANGLA_REASON)
        cancel_api(recruiter_csrf, 999999, BANGLA_REASON)
        cancel_api(recruiter_csrf, interview_id, csrf=False)

    lines = log_lines(caplog, "interviews.service")
    assert [(line["message"], line["result"]) for line in lines] == [
        ("interview.schedule", "ok"),
        ("interview.schedule", "clash"),
        ("interview.reschedule", "invalid"),
        ("interview.complete", "ok"),
        ("interview.cancel", "conflict"),
        ("interview.cancel", "not_found"),
        ("interview.cancel", "csrf_failed"),
    ]
    assert lines[0]["interview_id"] == interview_id
    assert lines[0]["application_id"] == application.id
    assert lines[0]["actor_id"] == recruiter.id
    assert lines[3]["actor_id"] == interviewer.id
    text = json.dumps(lines, ensure_ascii=False)
    for private in ("নুসরাত জাহান", "nusrat.log@example.com", BANGLA_NOTE, BANGLA_REASON):
        assert private not in text


# cancel_scheduled, called by the pipeline (BR5.1, BR5.2).


def test_br5_2_cancel_scheduled_cancels_each_scheduled_one_and_returns_the_count(
    recruiter, interviewer, second_interviewer, at_interview
):
    first = make_interview(at_interview, interviewer, TEN, ELEVEN)
    second = make_interview(at_interview, second_interviewer, ELEVEN, TWELVE)
    done = make_interview(
        at_interview, interviewer, dhaka(2026, 6, 11, 10), dhaka(2026, 6, 11, 11), "completed"
    )

    assert cancel_scheduled(at_interview.id, recruiter, FROZEN_NOW) == 2

    assert {reloaded(first).status, reloaded(second).status} == {"cancelled"}
    assert reloaded(done).status == "completed"
    entries = audit_entries("interview.cancelled")
    assert [entry.details for entry in entries] == [{"by_pipeline": True}] * 2
    assert {entry.target_id for entry in entries} == {first.id, second.id}


def test_br5_2_cancel_scheduled_with_nothing_scheduled_returns_0(recruiter, at_interview):
    assert cancel_scheduled(at_interview.id, recruiter, FROZEN_NOW) == 0
    assert audit_entries("interview.cancelled") == []


def test_br5_2_a_failing_audit_inside_cancel_scheduled_rolls_the_whole_move_back(
    recruiter, interviewer, at_interview
):
    interview = make_interview(at_interview, interviewer, TEN, ELEVEN)
    real_record = audit_services.record

    def record(actor, action, target, details):
        if action == "interview.cancelled":
            raise RuntimeError("audit failed")
        return real_record(actor, action, target, details)

    with (
        mock.patch.object(audit_services, "record", side_effect=record),
        pytest.raises(RuntimeError),
    ):
        PipelineService.move(at_interview.id, recruiter, FROZEN_NOW, "screening", "Moved back.", 1)

    application = reloaded_application(at_interview)
    assert (application.step, application.version) == ("interview", 1)
    assert event_count(at_interview) == 0
    assert reloaded(interview).status == "scheduled"
    assert audit_entries("interview.cancelled") == []
    assert audit_entries("application.moved") == []


def test_br5_2_a_rolled_back_move_writes_no_interview_cancel_ok_log_line(
    recruiter, interviewer, at_interview, caplog, django_capture_on_commit_callbacks
):
    make_interview(at_interview, interviewer, TEN, ELEVEN)

    with (
        caplog.at_level(logging.INFO, logger="interviews.service"),
        django_capture_on_commit_callbacks(execute=True),
        mock.patch.object(audit_services, "record", side_effect=RuntimeError("audit failed")),
        pytest.raises(RuntimeError),
    ):
        PipelineService.move(at_interview.id, recruiter, FROZEN_NOW, "screening", "Moved back.", 1)

    assert log_lines(caplog, "interviews.service") == []


def test_br5_2_the_pipeline_cancel_is_logged_with_ids_only(
    recruiter_csrf, recruiter, interviewer, at_interview, caplog, django_capture_on_commit_callbacks
):
    interview = make_interview(at_interview, interviewer, TEN, ELEVEN)

    with (
        caplog.at_level(logging.INFO, logger="interviews.service"),
        django_capture_on_commit_callbacks(execute=True),
    ):
        move_api(recruiter_csrf, at_interview.id, "screening", BANGLA_REASON, 1)

    [line] = log_lines(caplog, "interviews.service")
    assert (line["message"], line["result"]) == ("interview.cancel", "ok")
    assert (line["interview_id"], line["application_id"], line["actor_id"]) == (
        interview.id,
        at_interview.id,
        recruiter.id,
    )


# Query counts (NFR9.6).


def _queries(client, url) -> int:
    with CaptureQueriesContext(connection) as queries:
        assert client.get(url).status_code == 200
    return len(queries)


def _fill(open_job, interviewer, count, first=0):
    """`count` interviews for one interviewer, each its own applicant and half hour, starting
    at slot `first` so a second call never clashes with the first."""
    for n in range(first, first + count):
        application = make_application(open_job, "interview")
        start = dhaka(2026, 6, 15 + n // 8, 8 + n % 8)
        make_interview(application, interviewer, start, start.replace(minute=30))


@pytest.mark.parametrize("url", ["/api/v1/interviews", "/recruiter/interviews"])
def test_nfr9_6_the_recruiter_list_uses_as_many_queries_for_20_rows_as_for_1(
    recruiter_csrf, interviewer, open_job, url
):
    _fill(open_job, interviewer, 1)
    one_row = _queries(recruiter_csrf, url)
    _fill(open_job, interviewer, 19, first=1)

    assert _queries(recruiter_csrf, url) == one_row


@pytest.mark.parametrize("url", ["/api/v1/my/interviews", "/my/interviews"])
def test_nfr9_6_my_interviews_uses_as_many_queries_for_20_rows_as_for_1(
    interviewer_csrf, interviewer, open_job, url
):
    _fill(open_job, interviewer, 1)
    one_row = _queries(interviewer_csrf, url)
    _fill(open_job, interviewer, 19, first=1)

    assert _queries(interviewer_csrf, url) == one_row


def test_nfr9_6_a_schedule_uses_as_many_queries_with_20_interviews_booked_as_with_none(
    recruiter, interviewer, second_interviewer, open_job
):
    def schedule_queries(application, starts_at):
        with CaptureQueriesContext(connection) as queries:
            _book(recruiter, application, second_interviewer, starts_at, starts_at.replace(hour=16))
        return len(queries)

    empty = schedule_queries(make_application(open_job, "interview"), dhaka(2026, 6, 21, 15))
    _fill(open_job, interviewer, 20)

    assert schedule_queries(make_application(open_job, "interview"), dhaka(2026, 6, 22, 15)) == (
        empty
    )


# Constraints (BR2.4, NFR9.7).


def test_br2_4_both_clash_constraints_and_the_end_check_are_in_the_migration_and_the_database():
    migration = Path(settings.BASE_DIR, "interviews/migrations/0001_initial.py").read_text()
    names = ("no_interviewer_clash", "no_applicant_clash", "ends_after_starts")
    for name in names:
        assert f'name="{name}"' in migration


@pytest.mark.django_db
def test_br2_4_the_database_holds_the_constraints_and_the_list_index():
    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(cursor, "interviews_interview")

    assert {"no_interviewer_clash", "no_applicant_clash", "ends_after_starts"} <= set(constraints)
    assert constraints["interview_status_start"]["columns"] == ["status", "starts_at"]


# The answer's fields and markup shown as text (NFR5.28).


def test_the_interview_answer_has_exactly_its_documented_fields(
    recruiter_csrf, interviewer, at_interview
):
    body = schedule_api(recruiter_csrf, at_interview.id, interviewer.id, TEN, ELEVEN).json()

    assert set(body) == ANSWER_FIELDS
    assert set(body["application"]) == {"id", "name", "job"}
    assert set(body["interviewer"]) == {"id", "name"}


def test_nfr5_28_markup_in_a_note_and_a_reason_is_shown_as_text_on_both_pages(
    recruiter_csrf, interviewer_csrf, interviewer, open_job
):
    markup = "<img src=x onerror=alert(1)>"
    done = make_application(open_job, "interview")
    make_interview(done, interviewer, TEN, ELEVEN, "completed", note=markup)
    gone = make_application(open_job, "interview")
    make_interview(gone, interviewer, ELEVEN, TWELVE, "cancelled", cancel_reason=markup)

    pages = (
        recruiter_csrf.get("/recruiter/interviews").content.decode(),
        interviewer_csrf.get("/my/interviews").content.decode(),
    )

    for html in pages:
        assert markup not in html
        assert "&lt;img src=x onerror=alert(1)&gt;" in html


def test_nfr5_28_the_interview_screens_never_insert_html():
    base = Path(settings.BASE_DIR)
    templates = [
        base / "templates/recruiter/interviews.html",
        base / "templates/interviewer/my_interviews.html",
        base / "templates/interviews/table.html",
        base / "templates/interviews/slot_fields.html",
    ]
    scripts = [
        base / "static/js/interviews-panel.js",
        base / "static/js/my-interviews.js",
        base / "static/js/interview-slot.js",
    ]
    for template in templates:
        text = template.read_text()
        assert "x-html" not in text
        assert "|safe" not in text
    for script in scripts:
        assert "innerHTML" not in script.read_text()


def test_result_of_names_an_unknown_error_server_error():
    assert services.result_of(RuntimeError("boom")) == "server_error"
