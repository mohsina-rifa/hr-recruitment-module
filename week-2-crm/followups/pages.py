"""Follow-up rows for the lead detail page (BR3.11, BR3.16).

The page only shows the rows. Access is decided by the API and by the lead page: a manager
sees the rows and no action; the owner sees the actions on Planned rows only.
"""

from crm.paging import PAGE_SIZE
from domain_shared.time_core import dhaka_wall_clock
from followups.models import FollowUp


def follow_up_rows(lead) -> list[dict]:
    """The first page of the lead's follow-ups in scheduled order, each with its Dhaka time."""
    rows = (
        FollowUp.objects.filter(lead=lead)
        .select_related("owner")
        .order_by("scheduled_at", "id")[:PAGE_SIZE]
    )
    return [
        {
            "row": row,
            "when": dhaka_wall_clock(row.scheduled_at),
            "owner_name": row.owner.full_name,
        }
        for row in rows
    ]
