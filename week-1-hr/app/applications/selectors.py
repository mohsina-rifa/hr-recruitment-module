"""Read-side queries owned by the Applications area."""

from django.db.models import Count, IntegerField, OuterRef, QuerySet, Subquery
from django.db.models.functions import Coalesce

from applications.models import Application, PipelineEvent
from applications.rules import HIRED, STEPS
from core.errors import NotFound
from jobs.models import Job

ROW_FIELDS = (
    "id",
    "full_name",
    "step",
    "rejected_from",
    "version",
    "created_at",
    "job__id",
    "job__title",
)
SORT_ORDERS = {"newest": ("-created_at", "-id"), "oldest": ("created_at", "id")}


def hired_count(job_id: int) -> int:
    """Number of applications for the job at step Hired (contract C5, BR5.3)."""
    return Application.objects.filter(job_id=job_id, step=HIRED).count()


def hired_count_subquery():
    """The hired count as a query expression, correlated on the outer job's id.

    Lets the public list test "full" in SQL; it always agrees with hired_count(). A job
    with no hires has no group, so the count is Coalesced to 0 and the job stays listed.
    """
    hired = (
        Application.objects.filter(job=OuterRef("pk"), step=HIRED)
        .order_by()
        .values("job")
        .annotate(hired=Count("id"))
        .values("hired")
    )
    return Coalesce(Subquery(hired, output_field=IntegerField()), 0)


def get_application(application_id: int) -> Application:
    try:
        return Application.objects.select_related("job").get(pk=application_id)
    except Application.DoesNotExist:
        raise NotFound() from None


def job_id_of(application_id: int) -> int:
    """The application's job id, read without a lock; it never changes after applying."""
    job_id = Application.objects.filter(pk=application_id).values_list("job_id", flat=True).first()
    if job_id is None:
        raise NotFound()
    return job_id


def get_for_update(application_id: int) -> Application:
    """The application row, locked until the transaction ends; the second lock, after the job.

    No select_related: joining the job would lock the job row a second time.
    """
    try:
        return Application.objects.select_for_update().get(pk=application_id)
    except Application.DoesNotExist:
        raise NotFound() from None


def applicant_rows(filters: dict) -> QuerySet[Application]:
    """Applications matching the validated job and step filters, in the chosen stable order."""
    rows = Application.objects.select_related("job").only(*ROW_FIELDS)
    if filters.get("job") is not None:
        rows = rows.filter(job_id=filters["job"])
    if filters.get("step"):
        rows = rows.filter(step=filters["step"])
    return rows.order_by(*SORT_ORDERS[filters.get("sort") or "newest"])


def step_counts(job_id: int | None) -> dict[str, int]:
    """Applicants per step for the job filter only, every step present (BR4.4); one query."""
    applications = Application.objects.all()
    if job_id is not None:
        applications = applications.filter(job_id=job_id)
    grouped = applications.order_by().values("step").annotate(count=Count("id"))
    found = {row["step"]: row["count"] for row in grouped}
    return {step: found.get(step, 0) for step in STEPS}


def history_for(application_id: int) -> QuerySet[PipelineEvent]:
    """The application's moves, oldest first, id as the tiebreaker (BR3.1)."""
    return (
        PipelineEvent.objects.filter(application_id=application_id)
        .select_related("actor")
        .order_by("created_at", "id")
    )


def job_choices() -> list[tuple[int, str]]:
    """Every job as (id, title), for the applicants filter."""
    return list(Job.objects.order_by("title", "id").values_list("id", "title"))
