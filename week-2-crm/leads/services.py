"""Create and reassign a lead (BR2.3 to BR2.6, BR2.9 to BR2.11).

Both operations run in one transaction with their history event, so a failure leaves
neither the change nor the event. Reassigning changes the lead only; U3 extends this path.
"""

from django.db import transaction

from accounts.models import AppUser
from crm.api_errors import NotFound, ValidationFailed
from domain_shared.locks import lock_lead
from followups.services import move_planned
from history.models import EventType
from history.services import write_event
from leads import rules
from leads.models import Lead


def _owner_and_error(assignee) -> tuple[AppUser | None, str | None]:
    error = rules.assignee_error(assignee)
    if error:
        return None, error
    owner = AppUser.objects.filter(pk=assignee).first()
    error = rules.owner_role_error(owner.role if owner else None)
    return (None, error) if error else (owner, None)


def create_lead(manager: AppUser, name, assignee) -> Lead:
    fields = {}
    name_message = rules.name_error(name)
    if name_message:
        fields["name"] = name_message
    owner, owner_message = _owner_and_error(assignee)
    if owner_message:
        fields["assignee"] = owner_message
    if fields:
        raise ValidationFailed(fields=fields)

    with transaction.atomic():
        lead = Lead.objects.create(name=name, owner=owner)
        write_event(lead.pk, manager.pk, EventType.CREATED, {"owner_id": owner.pk})
    return lead


def reassign_lead(manager: AppUser, lead_id: int, assignee) -> Lead:
    with transaction.atomic():
        try:
            lock_lead(lead_id)
        except Lead.DoesNotExist as exc:
            raise NotFound() from exc
        # Read after the lock, so a second request sees the owner the first one stored.
        lead = Lead.objects.select_related("owner").get(pk=lead_id)

        new_owner, message = _owner_and_error(assignee)
        if not message:
            message = rules.same_owner_error(lead.owner_id, new_owner.pk)
        if message:
            raise ValidationFailed(fields={"assignee": message})

        previous_owner_id = lead.owner_id
        # Planned follow-ups move in this transaction, or the whole change is refused (BR3.12).
        move_planned(lead.pk, previous_owner_id, new_owner.pk)
        lead.owner = new_owner
        lead.save(update_fields=["owner"])
        write_event(
            lead.pk,
            manager.pk,
            EventType.REASSIGNED,
            {"from": previous_owner_id, "to": new_owner.pk},
        )
    return lead
