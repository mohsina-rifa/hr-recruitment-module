"""Write-side operations owned by the Interviews area (contract C7).

Order for every write (u5 functional-spec W1-W4): the field checks first, with no lock; then,
inside `locked()`, the application row lock, then (schedule and reschedule only) the sorted
advisory keys for the interviewer and applicant, then the interview row lock (C9 lock order,
the same order the pipeline uses when it cancels interviews, so the two never deadlock); then
the status and step checks; then the write and its audit entry, in one transaction. The
database exclusion constraints are the final judge of a clash (BR2.4): their error becomes
409 interviewer_clash or applicant_clash.

`complete` locks only the interview: the interviewer changes nothing about the application.
"""

import logging
from datetime import UTC, datetime

from django.db import connection, transaction
from rest_framework.exceptions import ValidationError

from applications import selectors as application_selectors
from applications.rules import INTERVIEW
from audit import services as audit
from core.errors import Conflict, Invalid, NotFound, TryAgain, to_problem
from core.locking import locked
from interviews import rules, selectors
from interviews.models import CANCELLED, COMPLETED, SCHEDULED, Interview
from interviews.serializers import (
    CancelSerializer,
    CompleteSerializer,
    RescheduleSerializer,
    ScheduleSerializer,
)

logger = logging.getLogger("interviews.service")

SCHEDULE_EVENT = "interview.schedule"
RESCHEDULE_EVENT = "interview.reschedule"
CANCEL_EVENT = "interview.cancel"
COMPLETE_EVENT = "interview.complete"
SCHEDULED_ACTION = "interview.scheduled"
RESCHEDULED_ACTION = "interview.rescheduled"
CANCELLED_ACTION = "interview.cancelled"
COMPLETED_ACTION = "interview.completed"
CLASH_CODES = frozenset({"interviewer_clash", "applicant_clash"})


def log_event(event: str, result: str, ids: dict) -> None:
    """One log line per call: ids and the result only, never a name, note or reason (NFR6.11)."""
    extra = {key: ids.get(key) for key in ("interview_id", "application_id", "actor_id")}
    logger.info(event, extra={**extra, "result": result})


def result_of(exc: Exception) -> str:
    if isinstance(exc, Invalid | ValidationError):
        return "invalid"
    if isinstance(exc, TryAgain):
        return "try_again"
    if isinstance(exc, Conflict):
        return "conflict"
    if isinstance(exc, NotFound):
        return "not_found"
    problem = to_problem(exc)
    return "clash" if problem and problem.code in CLASH_CODES else "server_error"


def _logged(event: str, ids: dict, work):
    """Run `work()` and log its outcome; `work` fills in the ids it learns along the way."""
    try:
        interview = work()
    except Exception as exc:
        log_event(event, result_of(exc), ids)
        raise
    log_event(event, "ok", ids)
    return interview


def _valid(serializer_class, data) -> dict:
    form = serializer_class(data=data)
    form.is_valid(raise_exception=True)
    return form.validated_data


def _utc(instant: datetime) -> str:
    return instant.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _slot(interview: Interview) -> dict:
    """What an audit entry records about a booking: ids and times only (NFR6.12)."""
    return {
        "starts_at": _utc(interview.starts_at),
        "ends_at": _utc(interview.ends_at),
        "interviewer_id": interview.interviewer_id,
    }


def _interviewer(user_id: int):
    """BR1.3: an active user with the interviewer role, else 422 naming interviewer."""
    interviewer = selectors.interviewers().filter(pk=user_id).first()
    if interviewer is None:
        raise Invalid("interviewer", rules.INTERVIEWER_MESSAGE)
    return interviewer


def _check_times(starts_at: datetime, ends_at: datetime) -> None:
    """BR1.4, then BR1.5: the weekend check needs an end after the start."""
    if ends_at <= starts_at:
        raise Invalid("ends_at", rules.ENDS_MESSAGE)
    field = rules.weekend_field(starts_at, ends_at)
    if field is not None:
        raise Invalid(field, rules.WEEKEND_MESSAGE)


def _merged_times(interview: Interview, fields: dict) -> tuple[datetime, datetime]:
    return fields.get("starts_at", interview.starts_at), fields.get("ends_at", interview.ends_at)


def _require_at_interview(application) -> None:
    if application.step != INTERVIEW:
        raise Conflict(rules.WRONG_STEP_MESSAGE)


def _require_scheduled(interview: Interview) -> None:
    if interview.status != SCHEDULED:
        raise Conflict(rules.NOT_SCHEDULED_MESSAGE)


def _mark_cancelled(interview: Interview, now: datetime, reason: str) -> None:
    interview.status = CANCELLED
    interview.cancelled_at = now
    interview.cancel_reason = reason
    interview.save(update_fields=["status", "cancelled_at", "cancel_reason"])


def _hold_slot_keys(interviewer_id: int, applicant_key: str) -> None:
    """Make bookings for the same interviewer or applicant wait for each other.

    Two clashing INSERTs into a GiST exclusion constraint can each wait on the other's
    uncommitted row, and PostgreSQL then ends one as a deadlock (try_again) instead of a
    clash. Transaction-level advisory locks, always taken in the same sorted order after
    the application lock, queue them first, so the second sees the committed row and gets
    the right clash code (AC5.2.6). They are released at commit or rollback.
    """
    keys = sorted([f"interviewer:{interviewer_id}", f"applicant:{applicant_key}"])
    with connection.cursor() as cursor:
        for key in keys:
            cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [key])


def _schedule(actor, now: datetime, data, ids: dict) -> Interview:
    fields = _valid(ScheduleSerializer, data)
    ids["application_id"] = fields["application"]
    application_selectors.job_id_of(fields["application"])
    interviewer = _interviewer(fields["interviewer"])
    _check_times(fields["starts_at"], fields["ends_at"])
    with locked():
        application = application_selectors.get_for_update(fields["application"])
        _require_at_interview(application)
        _hold_slot_keys(interviewer.id, application.email_key)
        # A clash fails this INSERT on its constraint; nothing is read to look for one.
        interview = Interview.objects.create(
            application=application,
            interviewer=interviewer,
            applicant_key=application.email_key,
            starts_at=fields["starts_at"],
            ends_at=fields["ends_at"],
            created_at=now,
        )
        audit.record(actor, SCHEDULED_ACTION, interview, _slot(interview))
    ids["interview_id"] = interview.id
    return interview


def _reschedule(interview_id: int, actor, data, ids: dict) -> Interview:
    current = selectors.get_interview(interview_id)
    ids["application_id"] = current.application_id
    fields = _valid(RescheduleSerializer, data)
    interviewer = _interviewer(fields["interviewer"]) if "interviewer" in fields else None
    _check_times(*_merged_times(current, fields))
    with locked():
        application = application_selectors.get_for_update(current.application_id)
        interview = selectors.get_for_update(interview_id)
        _require_scheduled(interview)
        _require_at_interview(application)
        before = _slot(interview)
        # Merged again with the row read under the lock, which is the one being changed.
        interview.starts_at, interview.ends_at = _merged_times(interview, fields)
        _check_times(interview.starts_at, interview.ends_at)
        if interviewer is not None:
            interview.interviewer = interviewer
        _hold_slot_keys(interview.interviewer_id, interview.applicant_key)
        # The same row is updated, so its old slot never clashes with itself (BR3.2).
        interview.save(update_fields=["starts_at", "ends_at", "interviewer"])
        audit.record(
            actor, RESCHEDULED_ACTION, interview, {"before": before, "after": _slot(interview)}
        )
    return interview


def _cancel(interview_id: int, actor, now: datetime, data, ids: dict) -> Interview:
    ids["application_id"] = selectors.application_id_of(interview_id)
    reason = _valid(CancelSerializer, data)["reason"]
    with locked():
        application_selectors.get_for_update(ids["application_id"])
        interview = selectors.get_for_update(interview_id)
        _require_scheduled(interview)
        _mark_cancelled(interview, now, reason)
        details = {"reason": reason} if reason else {}
        audit.record(actor, CANCELLED_ACTION, interview, {**details, "by_pipeline": False})
    return interview


def _complete(interview_id: int, interviewer, now: datetime, data, ids: dict) -> Interview:
    ids["application_id"] = selectors.get_mine(interviewer, interview_id).application_id
    note = _valid(CompleteSerializer, data)["note"]
    with locked():
        interview = selectors.get_for_update(interview_id)
        _require_scheduled(interview)
        if now < interview.ends_at:
            raise Conflict(rules.TOO_EARLY_MESSAGE)
        interview.status = COMPLETED
        interview.completed_at = now
        interview.note = note
        interview.save(update_fields=["status", "completed_at", "note"])
        # The note stays on the interview and is not copied into the audit (NFR6.12).
        audit.record(interviewer, COMPLETED_ACTION, interview, {})
    return interview


class InterviewService:
    """Each method answers the changed interview or raises the error its answer comes from.

    `now` is passed in by the caller (contract C2). `data` is the request body; the seed
    passes the same shape with datetime values.
    """

    @staticmethod
    def schedule(actor, now: datetime, data) -> Interview:
        ids = {"actor_id": actor.id}
        return _logged(SCHEDULE_EVENT, ids, lambda: _schedule(actor, now, data, ids))

    @staticmethod
    def reschedule(interview_id: int, actor, data) -> Interview:
        ids = {"actor_id": actor.id, "interview_id": interview_id}
        return _logged(RESCHEDULE_EVENT, ids, lambda: _reschedule(interview_id, actor, data, ids))

    @staticmethod
    def cancel(interview_id: int, actor, now: datetime, data) -> Interview:
        ids = {"actor_id": actor.id, "interview_id": interview_id}
        return _logged(CANCEL_EVENT, ids, lambda: _cancel(interview_id, actor, now, data, ids))

    @staticmethod
    def complete(interview_id: int, interviewer, now: datetime, data) -> Interview:
        ids = {"actor_id": interviewer.id, "interview_id": interview_id}
        return _logged(
            COMPLETE_EVENT, ids, lambda: _complete(interview_id, interviewer, now, data, ids)
        )


def cancel_scheduled(application_id: int, actor, now: datetime) -> int:
    """Cancel the application's Scheduled interviews and return how many were cancelled.

    Called by the pipeline inside its move's transaction when an applicant leaves Interview,
    after it has locked the application, so the interview locks come second (C9). Completed
    interviews stay Completed. Any error propagates, so the move rolls back with it (BR5.2).
    """
    interviews = selectors.scheduled_for_update(application_id)
    for interview in interviews:
        _mark_cancelled(interview, now, "")
        audit.record(actor, CANCELLED_ACTION, interview, {"by_pipeline": True})
        ids = {"interview_id": interview.id, "application_id": application_id, "actor_id": actor.id}
        # Logged only once the move commits, so a rolled-back move leaves no false "ok" line.
        transaction.on_commit(lambda ids=ids: log_event(CANCEL_EVENT, "ok", ids))
    return len(interviews)
