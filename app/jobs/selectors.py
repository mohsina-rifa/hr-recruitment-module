"""Read-side queries for jobs."""

from datetime import datetime

from django.db.models import F, QuerySet

from core.errors import NotFound
from core.time import dhaka_date
from jobs import rules
from jobs.models import Job

PUBLIC_ORDER = ("-published_at", "-id")


def _with_hired(queryset: QuerySet[Job]) -> QuerySet[Job]:
    # Imported here, not at module level: Applications depends on Jobs (SRS Components).
    from applications.selectors import hired_count_subquery

    return queryset.annotate(hired=hired_count_subquery())


def staff_jobs() -> QuerySet[Job]:
    return _with_hired(Job.objects.all()).order_by("-created_at", "-id")


def lock_job(job_id: int) -> Job:
    """The job row, locked until the transaction ends; always the first lock taken.

    Call only inside `core.locking.locked()`. Jobs' own writes and Applications' apply use
    it, so every change that depends on whether a job is open waits its turn on this row
    (lock order job -> application -> interview/offer).
    """
    try:
        return Job.objects.select_for_update().get(pk=job_id)
    except Job.DoesNotExist:
        raise NotFound() from None


def get_job(job_id: int) -> Job:
    try:
        return Job.objects.get(pk=job_id)
    except Job.DoesNotExist:
        raise NotFound() from None


def public_jobs(now: datetime) -> QuerySet[Job]:
    """Open jobs only, decided in the database before paging (BR1.1, BR2.1).

    `deadline >= today in Dhaka` is the same test as `now < 18:00 UTC on the deadline`,
    and `hired < openings` uses one grouped count, so the total and each page stay
    right when u4-pipeline-screen makes the hired count real. Drafts never appear.
    """
    published = Job.objects.filter(status=Job.Status.PUBLISHED, deadline__gte=dhaka_date(now))
    return _with_hired(published).filter(hired__lt=F("openings")).order_by(*PUBLIC_ORDER)


def get_public_job(job_id: int) -> Job:
    """Any job that has been published, open or closed; a draft is as unknown as a missing id."""
    try:
        return _with_hired(Job.objects.exclude(status=Job.Status.DRAFT)).get(pk=job_id)
    except Job.DoesNotExist:
        raise NotFound() from None


def public_choices(now: datetime) -> dict[str, list[str]]:
    """Departments and locations to offer in the search form, read from the open jobs."""
    open_jobs = public_jobs(now)
    return {
        name: list(open_jobs.order_by(name).values_list(name, flat=True).distinct())
        for name in ("department", "location")
    }


def attach_open_state(jobs, now: datetime) -> list[Job]:
    """Set `is_open` and `closed_reason` on jobs read with their hired count."""
    jobs = list(jobs)
    for job in jobs:
        job.is_open = rules.job_is_open(job, now, job.hired)
        job.closed_reason = rules.closed_reason(job, now, job.hired)
    return jobs
