"""Job writes. Each runs in one transaction and locks the job row first (job -> application ->
interview/offer), so openings and publishing are decided one request at a time per job."""

from datetime import datetime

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
