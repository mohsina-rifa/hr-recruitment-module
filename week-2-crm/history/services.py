"""History service (contract C8; BR2.6; U5 read).

Writes: insert only, there is no update or delete path (BR5.10). The database refuses both
anyway (BR5.11). Reads: one page of a lead's events in occurred-time then id order (BR5.8),
each with the actor's name, the Dhaka label and the facts for its type (BR5.9).
"""

from django.db import transaction

from accounts.models import AppUser
from crm.paging import paginate
from domain_shared.time_core import dhaka_label
from history.models import LeadEvent
from history.rules import facts_for


def write_event(lead_id: int, actor_id: int, event_type: str, detail: dict) -> LeadEvent:
    """Insert one event, inside the caller's transaction so it commits with the change."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("write_event must run inside the caller's transaction.")
    return LeadEvent.objects.create(
        lead_id=lead_id, actor_id=actor_id, event_type=event_type, detail=detail
    )


def history_page(lead, raw_page) -> dict:
    """One page of the lead's history. The page is checked before the query runs (422 first)."""
    queryset = (
        LeadEvent.objects.filter(lead=lead).select_related("actor").order_by("occurred_at", "id")
    )
    page = paginate(queryset, raw_page)
    names = _owner_names(page["results"])
    page["results"] = [_entry(event, names) for event in page["results"]]
    return page


def _owner_names(events) -> dict[int, str]:
    """Full names for every owner id the page refers to, in one query."""
    ids = set()
    for event in events:
        ids.add(event.actor_id)
        for key in ("owner_id", "from", "to"):
            value = event.detail.get(key)
            if isinstance(value, int):
                ids.add(value)
    return dict(AppUser.objects.filter(pk__in=ids).values_list("pk", "full_name"))


def _entry(event: LeadEvent, names: dict[int, str]) -> dict:
    return {
        "id": event.pk,
        "event_type": event.event_type,
        "actor_name": names.get(event.actor_id, ""),
        "occurred_dhaka": dhaka_label(event.occurred_at),
        "facts": facts_for(event.event_type, event.detail, names),
    }
