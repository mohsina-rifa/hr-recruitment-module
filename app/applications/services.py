"""Applying to a job (contract C6). One transaction under the job row lock per apply.

Order (rules.md): job exists and is not a draft (404) -> every field and the CV (422) ->
save the CV -> lock the job -> open check (409 conflict) -> insert, where the
`one_application_per_person` constraint turns a duplicate into 409 duplicate_application.
A stored CV is deleted on every failure, so a file is only kept with a committed
application (BR3.3).
"""

import logging
from datetime import datetime

from django.db import transaction

from applications import cv, rules, selectors
from applications.models import Application
from applications.serializers import ApplySerializer
from core.errors import Conflict, to_problem
from core.locking import locked
from jobs import selectors as job_selectors
from jobs.rules import job_is_open

logger = logging.getLogger("applications.apply")

APPLY_EVENT = "application.apply"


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
