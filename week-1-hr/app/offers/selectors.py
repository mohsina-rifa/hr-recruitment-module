"""Read-side queries owned by the Offers area.

Reads never write: a Sent offer past its cutoff is shown as Expired by the expired view below
(BR5.1) and is stored as Expired only by the next offer write (BR5.4).
"""

from datetime import datetime

from django.db.models import Case, IntegerField, Prefetch, Q, QuerySet, Value, When

from applications.rules import HIRED
from core.errors import NotFound
from core.time import dhaka_date
from offers import rules
from offers.models import ACCEPTED, EXPIRED, OPEN_STATUSES, SENT, Clause, Offer, OfferClause

NEWEST_FIRST = ("-created_at", "-id")


def _still_sent(now: datetime) -> Q:
    """Sent offers before their cutoff: expires_on not before today in Dhaka."""
    return Q(status=SENT, expires_on__gte=dhaka_date(now))


def _lapsed(now: datetime) -> Q:
    """Sent offers past their cutoff, which every read shows as Expired."""
    return Q(status=SENT, expires_on__lt=dhaka_date(now))


def reserved_count(job_id: int, now: datetime) -> int:
    """Openings reserved by offers for the job at the instant `now`, in one query (BR5.2).

    A Sent offer before its cutoff, plus an Accepted offer whose applicant is not yet Hired:
    a Hired applicant is counted once, in the hired count (AC6.9.3).
    """
    reserving = _still_sent(now) | (Q(status=ACCEPTED) & ~Q(application__step=HIRED))
    return Offer.objects.filter(reserving, application__job_id=job_id).count()


def has_accepted_offer(application_id: int) -> bool:
    """Whether the application has an Accepted offer: the gate for Offer -> Hired (BR7.1)."""
    return Offer.objects.filter(application_id=application_id, status=ACCEPTED).exists()


def has_open_offer(application_id: int) -> bool:
    """Whether the application has a Draft, Sent or Accepted offer (BR6.1)."""
    return Offer.objects.filter(application_id=application_id, status__in=OPEN_STATUSES).exists()


def has_lapsed_offer(application_id: int, now: datetime) -> bool:
    """Whether a Sent offer of the application is past its cutoff and still stored as Sent."""
    return Offer.objects.filter(_lapsed(now), application_id=application_id).exists()


def ids_of(offer_id: int) -> tuple[int, int]:
    """The offer's (job id, application id), read without a lock; neither ever changes."""
    row = (
        Offer.objects.filter(pk=offer_id)
        .values_list("application__job_id", "application_id")
        .first()
    )
    if row is None:
        raise NotFound()
    return row


def _readable(offers: QuerySet[Offer]) -> QuerySet[Offer]:
    """Everything an offer answer shows, in a fixed number of queries (NFR9.8)."""
    clauses = OfferClause.objects.order_by("position", "id")
    return offers.select_related("application__job").prefetch_related(
        Prefetch("clauses", queryset=clauses)
    )


def get_offer(offer_id: int) -> Offer:
    try:
        return _readable(Offer.objects.all()).get(pk=offer_id)
    except Offer.DoesNotExist:
        raise NotFound() from None


def for_application(application_id: int) -> QuerySet[Offer]:
    """The application's offers, newest first, id as the tiebreaker."""
    return _readable(Offer.objects.filter(application_id=application_id)).order_by(*NEWEST_FIRST)


def _status_filter(status: str, now: datetime) -> Q:
    """The status filter as every read shows it: Sent past its cutoff counts as Expired."""
    if status == SENT:
        return _still_sent(now)
    if status == EXPIRED:
        return Q(status=EXPIRED) | _lapsed(now)
    return Q(status=status)


def for_job(job_id: int | None, status: str | None, now: datetime) -> QuerySet[Offer]:
    """Offers for the Offers page: one job's or every job's, optionally of one shown status."""
    offers = Offer.objects.all()
    if job_id is not None:
        offers = offers.filter(application__job_id=job_id)
    if status:
        offers = offers.filter(_status_filter(status, now))
    return _readable(offers).order_by(*NEWEST_FIRST)


def get_for_update(offer_id: int) -> Offer:
    """The offer row, locked until the transaction ends; the last lock, after the application."""
    try:
        return Offer.objects.select_for_update().get(pk=offer_id)
    except Offer.DoesNotExist:
        raise NotFound() from None


def lapsed_for_update(application_id: int, now: datetime) -> list[Offer]:
    """The application's Sent offers past their cutoff, locked, oldest first."""
    offers = Offer.objects.select_for_update().filter(_lapsed(now), application_id=application_id)
    return list(offers.order_by("id"))


def open_for_update(application_id: int) -> Offer | None:
    """The application's open offer, locked; the `one_open_offer` index allows at most one."""
    offers = Offer.objects.select_for_update().filter(
        application_id=application_id, status__in=OPEN_STATUSES
    )
    return offers.first()


def catalogue() -> list[Clause]:
    """The clause catalogue by group (common, permanent, contract), then position (NFR5.32)."""
    group_order = Case(
        *(When(group=group, then=Value(index)) for index, group in enumerate(rules.GROUP_ORDER)),
        output_field=IntegerField(),
    )
    return list(Clause.objects.order_by(group_order, "position", "id"))
