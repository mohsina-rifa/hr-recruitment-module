"""Lead queries (BR2.7, BR2.12, BR2.13). Every list is ordered by id."""

from django.db.models import Q

from accounts.models import AppUser, Role
from leads.models import Lead


def visible_leads(user: AppUser, search: str | None = None):
    """All leads for a manager; only the caller's own leads for a salesperson.

    A search text matches a lead whose name or whose follow-up note contains it, case-insensitively
    (AC1.5.5, NFR8). The role scope is applied before the search, so it cannot be widened by it.
    """
    leads = Lead.objects.select_related("owner").order_by("id")
    if user.role != Role.MANAGER:
        leads = leads.filter(owner_id=user.pk)
    if search:
        leads = leads.filter(
            Q(name__icontains=search) | Q(follow_ups__note__icontains=search)
        ).distinct()
    return leads


def find_lead(lead_id: int) -> Lead | None:
    return Lead.objects.select_related("owner").filter(pk=lead_id).first()


def salespeople():
    return AppUser.objects.filter(role=Role.SALESPERSON).order_by("id")
