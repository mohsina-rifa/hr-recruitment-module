"""Job writes. Each runs in one transaction and locks the job row first (job -> application ->
interview/offer), so openings and publishing are decided one request at a time per job."""

from datetime import date, datetime

from audit.services import record
from core.errors import NotFound
from core.locking import locked
from jobs import rules
from jobs.models import Job


def _lock_job(job_id: int) -> Job:
    try:
        return Job.objects.select_for_update().get(pk=job_id)
    except Job.DoesNotExist:
        raise NotFound() from None


def committed_openings(job_id: int, now: datetime) -> tuple[int, int]:
    """Hired and reserved counts for a job; call only while holding its row lock.

    Imported here, not at module level: Applications and Offers depend on Jobs,
    so a module-level import would create a cycle (SRS Components).
    """
    from applications.selectors import hired_count
    from offers.selectors import reserved_count

    return hired_count(job_id), reserved_count(job_id, now)


def create_job(*, data: dict, now: datetime) -> Job:
    with locked():
        job = Job(**data, status=Job.Status.DRAFT, created_at=now, updated_at=now)
        job.save()
    return job


def edit_job(*, job_id: int, changes: dict, now: datetime) -> Job:
    with locked():
        job = _lock_job(job_id)
        if "openings" in changes:
            hired, reserved = committed_openings(job.id, now)
            rules.check_openings(changes["openings"], hired, reserved)
        if "deadline" in changes:
            rules.check_deadline_edit(job.status, changes["deadline"], now)
        for name, value in changes.items():
            setattr(job, name, value)
        job.updated_at = now
        job.save()
    return job


def publish_job(*, job_id: int, actor, now: datetime) -> Job:
    with locked():
        job = _lock_job(job_id)
        rules.check_publish(job.status, job.deadline, now)
        job.status = Job.Status.PUBLISHED
        job.published_at = now
        job.updated_at = now
        job.save(update_fields=["status", "published_at", "updated_at"])
        record(actor, "job.published", job, {"status": job.status})
    return job


def close_job(*, job_id: int, actor, now: datetime) -> Job:
    """Close a published job now; existing applicants carry on (BR5.1, BR1.4)."""
    with locked():
        job = _lock_job(job_id)
        rules.check_close(job.status)
        job.status = Job.Status.CLOSED
        job.updated_at = now
        job.save(update_fields=["status", "updated_at"])
        record(actor, "job.closed", job, {"status": job.status})
    return job


def check_reopenable(*, job_id: int, now: datetime) -> None:
    """The not-found and state checks of a reopen, for a request whose fields are invalid.

    BR5.5 puts 404 and 409 before 422, so a bad body is reported only for a job that
    could be reopened. Nothing is written.
    """
    from applications.selectors import hired_count

    with locked():
        job = _lock_job(job_id)
        rules.check_reopen_state(job, now, hired_count(job.id))


def reopen_job(*, job_id: int, actor, deadline: date, openings: int | None, now: datetime) -> Job:
    """Publish a closed, past-deadline or full job again as a fresh post (BR5.2-BR5.4)."""
    with locked():
        job = _lock_job(job_id)
        hired, reserved = committed_openings(job.id, now)
        rules.check_reopen(job, deadline, openings, hired, reserved, now)
        # Read under the lock, before the update, so the audit shows what this reopen replaced.
        details = {
            "status": {"from": job.status, "to": Job.Status.PUBLISHED},
            "deadline": {"from": job.deadline.isoformat(), "to": deadline.isoformat()},
        }
        if openings is not None and openings != job.openings:
            details["openings"] = {"from": job.openings, "to": openings}
            job.openings = openings
        job.status = Job.Status.PUBLISHED
        job.deadline = deadline
        job.published_at = now
        job.updated_at = now
        job.save(update_fields=["status", "deadline", "openings", "published_at", "updated_at"])
        record(actor, "job.reopened", job, details)
    return job
