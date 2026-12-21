"""Event facts on plain values: no database, no network (BR5.9; AC5.3.2 to AC5.3.4).

The service looks up the owner names and passes them in as `names`; this module only picks
the facts that each event type shows.
"""

from history.models import EventType


def _name(names: dict[int, str], user_id) -> str:
    return names.get(user_id, "")


def facts_for(event_type: str, detail: dict, names: dict[int, str]) -> dict:
    """The facts shown for one entry, by event type (BR5.9)."""
    if event_type == EventType.CREATED:
        return {"owner": _name(names, detail.get("owner_id"))}
    if event_type == EventType.REASSIGNED:
        return {
            "from_owner": _name(names, detail.get("from")),
            "to_owner": _name(names, detail.get("to")),
        }
    if event_type == EventType.PLANNED:
        return {"kind": detail.get("kind", ""), "time": detail.get("scheduled_at", "")}
    if event_type == EventType.RESCHEDULED:
        return {"from_time": detail.get("from", ""), "to_time": detail.get("to", "")}
    if event_type == EventType.DONE:
        return {"outcome": detail.get("outcome", "")}
    if event_type == EventType.CANCELLED:
        return {"reason": detail.get("reason", "")}
    return {}
