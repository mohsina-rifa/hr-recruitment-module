"""Applying to a job and moving an applicant along the pipeline (contract C6).

Apply order (rules.md): job exists and is not a draft (404) -> every field and the CV (422)
-> save the CV -> lock the job -> open check (409 conflict) -> insert, where the
`one_application_per_person` constraint turns a duplicate into 409 duplicate_application.
A stored CV is deleted on every failure, so a file is only kept with a committed
application (BR3.3).

Move order (u4 functional-spec W1): applicant exists (404) -> every field (422) -> lock the
job, then the applicant -> version (409) -> allowed move (409) -> reason (422) -> gates
(409) -> write the step, the history entry and the audit entry -> side effects. Every
refusal comes before the first write, and everything is one transaction.
"""

import logging
from datetime import datetime

from django.db import transaction
from rest_framework.exceptions import ValidationError

from applications import cv, rules, selectors
from applications.models import Application, PipelineEvent
from applications.serializers import ApplySerializer, MoveSerializer
from audit import services as audit
from core.errors import Conflict, Invalid, NotFound, TryAgain, to_problem
from core.locking import locked
from jobs import selectors as job_selectors
from jobs.rules import job_is_open

logger = logging.getLogger("applications.apply")
pipeline_logger = logging.getLogger("applications.pipeline")

APPLY_EVENT = "application.apply"
MOVE_EVENT = "application.move"
MOVED_ACTION = "application.moved"

# Why a move was refused with 409; the log tells a stale version from a refused move.
CONFLICT = "conflict"
STALE = "stale"
GATE = "gate"
STALE_MESSAGE = "This applicant was changed a moment ago. Check the current step and try again."
GATE_MESSAGES = {
    (rules.INTERVIEW, rules.OFFER): "Moving to Offer needs a completed interview.",
    (rules.OFFER, rules.HIRED): "Moving to Hired needs an accepted offer.",
}


def log_apply(job_id: int, result: str, application_id: int | None = None) -> None:
    """One log line per apply: ids and the result code only, never a name, email or file name."""
    extra = {"job_id": job_id, "result": result}
    if application_id is not None:
        extra["application_id"] = application_id
    logger.info(APPLY_EVENT, extra=extra)


def result_code(exc: Exception) -> str:
    problem = to_problem(exc)
    return problem.code if problem else "server_error"


def _checked_fields(full_name, email, cv_file) -> dict:
    # A field that was not sent stays out, so the serializer reports it as missing.
    sent = {"full_name": full_name, "email": email, "cv": cv_file}
    form = ApplySerializer(data={name: value for name, value in sent.items() if value is not None})
    form.is_valid(raise_exception=True)
    return form.validated_data


def _insert(job_id: int, fields: dict, stored_name: str, now: datetime) -> Application:
    checked: cv.CheckedCv = fields["cv"]
    with locked():
        job = job_selectors.lock_job(job_id)
        if not job_is_open(job, now, selectors.hired_count(job_id)):
            raise Conflict(rules.CLOSED_MESSAGE)
        # A savepoint, so the constraint error ends only this insert.
        with transaction.atomic():
            return Application.objects.create(
                job=job,
                full_name=fields["full_name"],
                email=fields["email"],
                email_key=rules.normalise_email(fields["email"]),
                cv_file=stored_name,
                cv_original_name=cv.clean_filename(checked.file.name, checked.kind),
                cv_type=checked.kind,
                cv_size=checked.file.size,
                snapshot_salary_min=job.salary_min,
                snapshot_salary_max=job.salary_max,
                snapshot_employment_type=job.employment_type,
                created_at=now,
            )


def _apply(job_id: int, full_name, email, cv_file, now: datetime) -> Application:
    job_selectors.get_public_job(job_id)
    fields = _checked_fields(full_name, email, cv_file)
    # Saved before the lock, so a slow disk never holds up a close or reopen of the job.
    stored_name = cv.store_cv(fields["cv"])
    try:
        return _insert(job_id, fields, stored_name, now)
    except BaseException:
        # Wraps the whole locked block, so it also runs for the TryAgain that `locked()`
        # raises on its way out and for a failed commit.
        cv.delete_cv(stored_name)
        raise


class ApplyService:
    @staticmethod
    def apply(job_id: int, full_name, email, cv_file, now: datetime) -> Application:
        """Create the application at step Applied, or raise the error its answer comes from.

        `now` is passed in by the caller (NFR2.3); `cv_file` is the uploaded file.
        """
        try:
            application = _apply(job_id, full_name, email, cv_file, now)
        except Exception as exc:
            log_apply(job_id, result_code(exc))
            raise
        log_apply(job_id, "created", application.id)
        return application


class MoveRefused(Conflict):
    """A 409 for a move, carrying the current step and the moves allowed from it (NFR1.10).

    `reason` (conflict, stale or gate) is for the log only; the body gets the message.
    """

    def __init__(self, reason: str, message: str, application: Application):
        super().__init__(
            message,
            current_step=application.step,
            allowed_moves=rules.allowed_moves_list(application.step, application.rejected_from),
        )
        self.reason = reason


def log_move(application_id: int, recruiter_id, from_step, to_step, result: str) -> None:
    """One log line per move: ids, steps and the result, never a name, email or reason."""
    extra = {"application_id": application_id, "recruiter_id": recruiter_id, "result": result}
    if from_step:
        extra["from_step"] = from_step
    if isinstance(to_step, str) and to_step in rules.STEPS:
        extra["to_step"] = to_step
    pipeline_logger.info(MOVE_EVENT, extra=extra)


def move_result(exc: Exception) -> str:
    if isinstance(exc, MoveRefused):
        return STALE if exc.reason == STALE else CONFLICT
    if isinstance(exc, Invalid | ValidationError):
        return "invalid"
    if isinstance(exc, TryAgain):
        return "try_again"
    if isinstance(exc, NotFound):
        return "not_found"
    return "server_error"


def _checked_move(to_step, reason, version) -> dict:
    # A field that was not sent stays out, so the serializer reports it as missing.
    sent = {"to_step": to_step, "reason": reason, "version": version}
    form = MoveSerializer(data={name: value for name, value in sent.items() if value is not None})
    form.is_valid(raise_exception=True)
    return {**form.validated_data, "reason": form.validated_data.get("reason", "")}


def _check_gate(application: Application, to_step: str) -> None:
    # Imported here, not at module level: Interviews and Offers depend on Applications (ADR-002).
    from interviews import selectors as interview_selectors
    from offers import selectors as offer_selectors

    gates = {
        (rules.INTERVIEW, rules.OFFER): interview_selectors.has_completed_interview,
        (rules.OFFER, rules.HIRED): offer_selectors.has_accepted_offer,
    }
    passes = gates.get((application.step, to_step))
    if passes is not None and not passes(application.id):
        raise MoveRefused(GATE, GATE_MESSAGES[(application.step, to_step)], application)


def _run_side_effects(application_id: int, from_step: str, to_step: str, actor, now) -> None:
    """Inside the move's transaction, so a failure here rolls the whole move back (BR5.2)."""
    from interviews import services as interview_services
    from offers import services as offer_services

    if from_step == rules.INTERVIEW:
        interview_services.cancel_scheduled(application_id, actor, now)
    if to_step in (rules.REJECTED, rules.WITHDRAWN) or (from_step, to_step) == (
        rules.OFFER,
        rules.INTERVIEW,
    ):
        offer_services.withdraw_open_offer(application_id, actor, now)


def _check_move(application: Application, fields: dict) -> None:
    """Every refusal, in BR2.1 -> BR1.4 -> BR1.2 -> BR1.8 order, before anything is written."""
    if fields["version"] != application.version:
        raise MoveRefused(STALE, STALE_MESSAGE, application)
    allowed = rules.allowed_moves(application.step, application.rejected_from)
    move = allowed.get(fields["to_step"])
    if move is None:
        message = f"This move is not allowed from {Application.Step(application.step).label}."
        raise MoveRefused(CONFLICT, message, application)
    if move.reason_required and not fields["reason"]:
        raise Invalid("reason", rules.REASON_REQUIRED_MESSAGE)
    _check_gate(application, fields["to_step"])


def _apply_move(application: Application, actor, now: datetime, fields: dict) -> Application:
    from_step, to_step = application.step, fields["to_step"]
    application.rejected_from = from_step if to_step == rules.REJECTED else ""
    application.step = to_step
    application.version += 1
    application.save(update_fields=["step", "rejected_from", "version"])
    PipelineEvent.objects.create(
        application=application,
        actor=actor,
        from_step=from_step,
        to_step=to_step,
        reason=fields["reason"],
        created_at=now,
    )
    audit.record(actor, MOVED_ACTION, application, {"step": {"from": from_step, "to": to_step}})
    _run_side_effects(application.id, from_step, to_step, actor, now)
    return application


def _move(application_id: int, actor, now: datetime, values: tuple, seen: dict) -> Application:
    job_id = selectors.job_id_of(application_id)
    fields = _checked_move(*values)
    with locked():
        job = job_selectors.lock_job(job_id)
        application = selectors.get_for_update(application_id)
        seen["from_step"] = application.step
        _check_move(application, fields)
        moved = _apply_move(application, actor, now, fields)
    # The job row read under the lock, so the answer needs no further query.
    moved.job = job
    return moved


class PipelineService:
    @staticmethod
    def move(application_id: int, actor, now: datetime, to_step, reason, version) -> Application:
        """Move the applicant to `to_step`, or raise the error its answer comes from.

        `now` is passed in by the caller (NFR2.4). `reason` is cleaned here as well as by
        the API, so callers such as the seed store the same form.
        """
        seen = {}
        try:
            application = _move(application_id, actor, now, (to_step, reason, version), seen)
        except Exception as exc:
            log_move(application_id, actor.id, seen.get("from_step"), to_step, move_result(exc))
            raise
        log_move(application_id, actor.id, seen["from_step"], to_step, "moved")
        return application
