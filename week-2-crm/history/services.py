"""History write service (contract C8; BR2.6). Insert only: there is no update or delete path."""

from django.db import transaction

from history.models import LeadEvent


def write_event(lead_id: int, actor_id: int, event_type: str, detail: dict) -> LeadEvent:
    """Insert one event, inside the caller's transaction so it commits with the change."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("write_event must run inside the caller's transaction.")
    return LeadEvent.objects.create(
        lead_id=lead_id, actor_id=actor_id, event_type=event_type, detail=detail
    )
