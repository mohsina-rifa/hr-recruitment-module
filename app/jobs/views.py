"""The recruiter screen shell with its jobs panel (US1.4, US1.5)."""

from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from core.auth import RECRUITER, staff_page_required
from core.errors import Invalid
from core.pagination import paginate
from jobs import selectors
from jobs.models import Job
from jobs.serializers import JobSerializer


@ensure_csrf_cookie
@staff_page_required(RECRUITER)
def recruiter_jobs_page(request):
    try:
        page = paginate(selectors.staff_jobs(), request.GET)
    except Invalid:
        # A hand-edited page number in the address bar falls back to the first page.
        page = paginate(selectors.staff_jobs(), {})
    jobs = page["results"]
    shown_so_far = page["page"] * page["page_size"]
    context = {
        "page": page,
        "previous_page": page["page"] - 1 if page["page"] > 1 else None,
        "next_page": page["page"] + 1 if shown_so_far < page["count"] else None,
        "jobs": jobs,
        "jobs_data": JobSerializer(jobs, many=True).data,
        "employment_types": Job.EmploymentType.choices,
    }
    return render(request, "recruiter/jobs.html", context)
