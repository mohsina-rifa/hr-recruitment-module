"""Read-side queries for jobs."""

from datetime import datetime

from django.db.models import QuerySet

from core.errors import NotFound
from core.time import dhaka_date
from jobs.models import Job


def staff_jobs() -> QuerySet[Job]:
    return Job.objects.order_by("-created_at", "-id")


def get_job(job_id: int) -> Job:
    try:
        return Job.objects.get(pk=job_id)
    except Job.DoesNotExist:
        raise NotFound() from None


def public_jobs(now: datetime) -> QuerySet[Job]:
    """Jobs job seekers may see: published, deadline not passed; drafts never (BR4.3).

    u2-public-jobs adds the filters, the "full" check and the closed-job rules.
    """
    return Job.objects.filter(status=Job.Status.PUBLISHED, deadline__gte=dhaka_date(now)).order_by(
        "-published_at", "-id"
    )
