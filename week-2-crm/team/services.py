"""Team page read: the salesperson list with Overdue and weekly Done counts (US5.1, US5.2).

Read only: nothing is stored (BR5.6). The page is checked before any query (422 naming `page`).
The salesperson list is one query, and the counts are one aggregate query for the page, so the
number of queries does not grow with the team size (P5.1).
"""

from django.db.models import Count, Q

from accounts.models import AppUser, Role
from crm.paging import PAGE_SIZE, parse_page
from domain_shared.time_core import DHAKA_TZ, dhaka_day_bounds, dhaka_today, week_window
from followups.models import FollowUp, FollowUpStatus
from team.rules import team_rows


def _week_text(moment) -> str:
    """A window edge in Dhaka time, for the response: 2026-12-13T00:00+06:00."""
    return moment.astimezone(DHAKA_TZ).isoformat(timespec="minutes")


def team_page(raw_page) -> dict:
    page = parse_page(raw_page)
    today = dhaka_today()
    day_start, _ = dhaka_day_bounds(today)
    week_start, week_end = week_window(today)

    salespeople = AppUser.objects.filter(role=Role.SALESPERSON).order_by("id")
    start = (page - 1) * PAGE_SIZE
    people = list(salespeople[start : start + PAGE_SIZE])
    owner_ids = [person.pk for person in people]

    counts = {}
    aggregate = (
        FollowUp.objects.filter(owner_id__in=owner_ids)
        .values("owner_id")
        .annotate(
            overdue=Count(
                "id",
                filter=Q(status=FollowUpStatus.PLANNED, scheduled_at__lt=day_start),
            ),
            done=Count(
                "id",
                filter=Q(
                    status=FollowUpStatus.DONE,
                    completed_at__gte=week_start,
                    completed_at__lt=week_end,
                ),
            ),
        )
    )
    for row in aggregate:
        counts[row["owner_id"]] = row

    return {
        "dhaka_today": today.isoformat(),
        "week": {"start": _week_text(week_start), "end": _week_text(week_end)},
        "page": page,
        "page_size": PAGE_SIZE,
        "results": team_rows([(p.pk, p.full_name) for p in people], counts),
    }
