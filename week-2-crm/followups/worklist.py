"""Worklist read for one salesperson: Overdue, Today and Upcoming (US4.1 to US4.4).

Read only: nothing is locked, written or recorded in history (BR4.11). Each group is one
bounded query: the caller's PLANNED rows, the UTC range of their Dhaka day, sorted by
scheduled time then id, and one page of 50 (SC4.1, P4.1). The page is checked before any
query runs, so a bad page returns 422 with no rows (S4.2).
"""

from crm.paging import PAGE_SIZE, parse_page
from domain_shared.time_core import dhaka_day_bounds, dhaka_today
from followups.models import FollowUp, FollowUpStatus


def _planned_for(owner_id: int):
    return (
        FollowUp.objects.filter(owner_id=owner_id, status=FollowUpStatus.PLANNED)
        .select_related("lead", "owner")
        .order_by("scheduled_at", "id")
    )


def _page_of(queryset, page: int) -> dict:
    """One page of a group. One extra row shows whether a next page exists; it is not returned."""
    start = (page - 1) * PAGE_SIZE
    rows = list(queryset[start : start + PAGE_SIZE + 1])
    return {
        "results": rows[:PAGE_SIZE],
        "page": page,
        "page_size": PAGE_SIZE,
        "has_next": len(rows) > PAGE_SIZE,
    }


def build_worklist(owner_id: int, raw_page) -> dict:
    """The three groups for the caller on today's Dhaka date. `raw_page` is checked first (422)."""
    page = parse_page(raw_page)
    today = dhaka_today()
    day_start, day_end = dhaka_day_bounds(today)
    planned = _planned_for(owner_id)
    today_rows = planned.filter(scheduled_at__gte=day_start, scheduled_at__lt=day_end)
    return {
        "dhaka_today": today,
        "overdue": _page_of(planned.filter(scheduled_at__lt=day_start), page),
        "today": _page_of(today_rows, page),
        "upcoming": _page_of(planned.filter(scheduled_at__gte=day_end), page),
    }
