"""Follow-up rows for the lead detail page (BR3.11, BR3.16).

The page only shows the rows. Access is decided by the API and by the lead page: a manager
sees the rows and no action; the owner sees the actions on Planned rows only.
"""

from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from accounts.models import Role
from accounts.services import current_user
from crm.api_errors import ApiError
from crm.paging import PAGE_SIZE
from domain_shared.time_core import dhaka_wall_clock
from followups.models import FollowUp
from followups.worklist import build_worklist

GROUP_TITLES = (("overdue", "Overdue"), ("today", "Today"), ("upcoming", "Upcoming"))


@require_GET
def worklist_page(request):
    """The salesperson's worklist screen (US4.1 to US4.4). A manager is sent to the lead list."""
    user = current_user(request)
    if user is None:
        return redirect("login")
    if user.role != Role.SALESPERSON:
        return redirect("lead-list")
    try:
        worklist = build_worklist(user.pk, request.GET.get("page"))
    except ApiError:
        worklist = build_worklist(user.pk, None)
    groups = [
        {
            "key": key,
            "title": title,
            "rows": [_worklist_row(row) for row in worklist[key]["results"]],
        }
        for key, title in GROUP_TITLES
    ]
    page = worklist["overdue"]["page"]
    has_next = any(worklist[key]["has_next"] for key, _ in GROUP_TITLES)
    context = {
        "user": user,
        "dhaka_today": worklist["dhaka_today"].isoformat(),
        "groups": groups,
        "page": page,
        "previous_page": page - 1 if page > 1 else None,
        "next_page": page + 1 if has_next else None,
    }
    return render(request, "followups/worklist.html", context)


def _worklist_row(row: FollowUp) -> dict:
    return {"row": row, "when": dhaka_wall_clock(row.scheduled_at), "lead_name": row.lead.name}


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
