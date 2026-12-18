"""Read-side queries owned by the Interviews area."""

from django.contrib.auth import get_user_model
from django.db.models import QuerySet

from core.auth import INTERVIEWER
from core.errors import NotFound
from interviews.models import COMPLETED, SCHEDULED, Interview
from interviews.rules import ORDER_BY, ORDER_KEYS


def has_completed_interview(application_id: int) -> bool:
    """Whether the application has a Completed interview: the gate for Interview -> Offer.

    Cancelled interviews never count (BR2.3, BR5.1). The pipeline calls this under its
    application lock (contract C7).
    """
    return Interview.objects.filter(application_id=application_id, status=COMPLETED).exists()


def _ordered(rows: QuerySet[Interview]) -> QuerySet[Interview]:
    # One query for a whole page: the applicant, the job and the interviewer are joined.
    joined = rows.select_related("application__job", "interviewer")
    return joined.annotate(**ORDER_KEYS).order_by(*ORDER_BY)


def recruiter_list(filters: dict) -> QuerySet[Interview]:
    """Every interview matching the validated status and interviewer filters (BR6.1)."""
    rows = Interview.objects.all()
    if filters.get("status"):
        rows = rows.filter(status=filters["status"])
    if filters.get("interviewer") is not None:
        rows = rows.filter(interviewer_id=filters["interviewer"])
    return _ordered(rows)


def mine(interviewer) -> QuerySet[Interview]:
    """Only this interviewer's interviews; every My interviews lookup goes through it (BR4.1)."""
    return _ordered(Interview.objects.filter(interviewer=interviewer))


def get_mine(interviewer, interview_id: int) -> Interview:
    """Another interviewer's interview is NotFound, exactly like a missing one (NFR5.25)."""
    try:
        return mine(interviewer).get(pk=interview_id)
    except Interview.DoesNotExist:
        raise NotFound() from None


def get_interview(interview_id: int) -> Interview:
    try:
        return Interview.objects.select_related("application__job", "interviewer").get(
            pk=interview_id
        )
    except Interview.DoesNotExist:
        raise NotFound() from None


def application_id_of(interview_id: int) -> int:
    """The interview's application id, read without a lock; it never changes."""
    application_id = (
        Interview.objects.filter(pk=interview_id).values_list("application_id", flat=True).first()
    )
    if application_id is None:
        raise NotFound()
    return application_id


def get_for_update(interview_id: int) -> Interview:
    """The interview row, locked until the transaction ends; taken after the application."""
    return Interview.objects.select_for_update().get(pk=interview_id)


def scheduled_for_update(application_id: int) -> list[Interview]:
    """The application's Scheduled interviews, locked, in id order so the lock order is fixed."""
    rows = Interview.objects.select_for_update().filter(
        application_id=application_id, status=SCHEDULED
    )
    return list(rows.order_by("id"))


def interviewers() -> QuerySet:
    """Active interviewers by name, to choose from when booking (BR1.6)."""
    users = get_user_model().objects.filter(role=INTERVIEWER, is_active=True)
    return users.order_by("full_name", "id")
