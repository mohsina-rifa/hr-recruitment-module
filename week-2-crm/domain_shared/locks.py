"""Lock helpers (contract C9, SRS 3.9 lock order).

The lock order is fixed: the lead row first, then the Planned follow-up rows by ascending id.
`lock_lead` is built in U2; `lock_planned` is built in U3 and until then fails loudly rather
than silently not locking.
"""

from django.db import transaction


def lock_lead(lead_id: int) -> None:
    """Lock one lead row until the caller's transaction ends (select_for_update).

    Raises Lead.DoesNotExist when the lead is gone. Must run inside a transaction.
    """
    from leads.models import Lead

    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("lock_lead must run inside a transaction.")
    Lead.objects.select_for_update().only("id").get(pk=lead_id)


def lock_planned(owner_ids) -> list:
    """Lock the PLANNED follow-up rows of the given owners, in ascending id order.

    Runs inside the caller's transaction, after lock_lead (SRS 3.9 order). Locking every
    owner in one query, sorted by id, keeps two concurrent moves from deadlocking.
    Returns the locked rows.
    """
    from followups.models import FollowUp, FollowUpStatus

    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("lock_planned must run inside a transaction.")
    return list(
        FollowUp.objects.select_for_update()
        .filter(owner_id__in=list(owner_ids), status=FollowUpStatus.PLANNED)
        .order_by("id")
    )
