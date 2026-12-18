"""Pages owned by Interviews (u5 W6): the recruiter's Interviews page and the interviewer's
My interviews. Each arrives complete with its first page, so the list and the pager work as
links with JavaScript off; interviews-panel.js and my-interviews.js add fetching and the
dialogs. Times are shown in Dhaka time (NFR2.5)."""

from datetime import datetime

from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.exceptions import ValidationError

from core.auth import INTERVIEWER, RECRUITER, staff_page_required
from core.errors import Invalid
from core.pagination import page_links, paginate_or_first
from core.time import to_dhaka
from interviews import selectors
from interviews.models import Interview
from interviews.serializers import InterviewSerializer, parse_interview_query

FILTER_ERROR = "Some filters are not valid. Clear the filters to see every interview."
PAGE_ERROR = "This page is not valid. Open the first page of your interviews instead."
EMPTY_PANEL = {"rows": [], "paging": {}}


def _day_and_time(instant: datetime) -> str:
    return f"{instant.day} {instant:%b %Y}, {instant:%H:%M}"


def slot_text(starts_at: datetime, ends_at: datetime) -> str:
    """e.g. "15 Jun 2026, 10:00 to 11:00 (Dhaka time)"; the end day is named when it differs."""
    start, end = to_dhaka(starts_at), to_dhaka(ends_at)
    last = f"{end:%H:%M}" if start.date() == end.date() else _day_and_time(end)
    return f"{_day_and_time(start)} to {last} (Dhaka time)"


def _list_context(page: dict, params) -> dict:
    rows = page["results"]
    for row in rows:
        row.slot_text = slot_text(row.starts_at, row.ends_at)
    return {
        "page": page,
        "rows": rows,
        # The script starts from exactly what the server showed (filters come from the link).
        "panel_data": {
            "rows": InterviewSerializer(rows, many=True).data,
            "paging": {key: page[key] for key in ("count", "page", "page_size")},
        },
        **page_links(page, params),
    }


@ensure_csrf_cookie
@staff_page_required(RECRUITER)
def recruiter_interviews_page(request):
    context = {
        "values": request.GET,
        "status_choices": Interview.Status.choices,
        "interviewer_choices": list(selectors.interviewers().values_list("id", "full_name")),
    }
    try:
        query = parse_interview_query(request.GET)
        page = paginate_or_first(selectors.recruiter_list(query), request.GET)
    except ValidationError:
        context.update(filter_error=FILTER_ERROR, rows=[], panel_data=EMPTY_PANEL)
        return render(request, "recruiter/interviews.html", context, status=422)
    context.update(_list_context(page, request.GET))
    return render(request, "recruiter/interviews.html", context)


@ensure_csrf_cookie
@staff_page_required(INTERVIEWER)
def my_interviews_page(request):
    try:
        page = paginate_or_first(selectors.mine(request.user), request.GET)
    except Invalid:
        context = {"page_error": PAGE_ERROR, "rows": [], "panel_data": EMPTY_PANEL}
        return render(request, "interviewer/my_interviews.html", context, status=422)
    return render(request, "interviewer/my_interviews.html", _list_context(page, request.GET))
