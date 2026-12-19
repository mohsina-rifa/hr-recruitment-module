"""Lead queries (BR2.7, BR2.12, BR2.13). Every list is ordered by id."""

from accounts.models import AppUser, Role
from leads.models import Lead


def visible_leads(user: AppUser):
    """All leads for a manager; only the caller's own leads for a salesperson."""
    leads = Lead.objects.select_related("owner").order_by("id")
    if user.role == Role.MANAGER:
        return leads
    return leads.filter(owner_id=user.pk)


def find_lead(lead_id: int) -> Lead | None:
    return Lead.objects.select_related("owner").filter(pk=lead_id).first()


def salespeople():
    return AppUser.objects.filter(role=Role.SALESPERSON).order_by("id")
