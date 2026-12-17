"""Pages: the public job list and job page (US2.1-US2.3), the error pages, and the
recruiter screen with its jobs panel (US1.4, US1.5, US2.5).

The public pages are complete when they arrive, so they work with JavaScript off.
"""

from django.http import Http404, HttpResponseServerError
from django.shortcuts import render
from django.template import loader
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.exceptions import ValidationError

from core import time as clock
from core.auth import RECRUITER, staff_page_required
from core.errors import Invalid, NotFound
from core.pagination import paginate
from jobs import filters, rules, selectors
from jobs.models import Job
from jobs.serializers import JobSerializer

LIST_ONLY_FIELDS = ("ordering", "page", "page_size")


def _page_links(page: dict, params) -> dict:
    """Previous and next links that keep every other field of the query (BR3.7)."""

    def link(number):
        query = params.copy()
        query["page"] = number
        return f"?{query.urlencode()}"

    shown_so_far = page["page"] * page["page_size"]
    return {
        "previous_url": link(page["page"] - 1) if page["page"] > 1 else None,
        "next_url": link(page["page"] + 1) if shown_so_far < page["count"] else None,
    }


def _messages(detail) -> dict[str, str]:
    return {name: " ".join(str(text) for text in texts) for name, texts in detail.items()}


def _with_salary_text(jobs):
    for job in jobs:
        job.salary_text = f"{job.salary_min:,}–{job.salary_max:,} BDT"
    return jobs


def job_list_page(request):
    now = clock.now_utc()
    choices = selectors.public_choices(now)
    context = {
        "values": request.GET,
        "choices": {name: [(value, value) for value in values] for name, values in choices.items()},
        "employment_types": Job.EmploymentType.choices,
        "searched": any(request.GET.get(name) for name in filters.SEARCH_FIELDS),
    }
    try:
        query = filters.parse_public_query(request.GET)
    except ValidationError as exc:
        errors = _messages(exc.detail)
        context["errors"] = errors
        # Fields with no control in the form get their message in the summary instead.
        context["list_errors"] = [
            (name, errors[name]) for name in LIST_ONLY_FIELDS if name in errors
        ]
        return render(request, "public/job_list.html", context, status=422)
    page = paginate(filters.search_public_jobs(now, query.search), request.GET)
    context["page"] = page
    context["jobs"] = _with_salary_text(page["results"])
    context.update(_page_links(page, request.GET))
    return render(request, "public/job_list.html", context)


def job_page_context(job_id) -> dict:
    """The public job page's job, with its open state; Http404 for a draft or unknown id.

    Applications uses it too, to show the same page again after a refused application.
    """
    try:
        job = selectors.get_public_job(job_id)
    except NotFound:
        raise Http404 from None
    [job] = _with_salary_text(selectors.attach_open_state([job], clock.now_utc()))
    return {"job": job}


def job_detail_page(request, job_id):
    # Imported here, not at module level: Applications depends on Jobs (SRS Components),
    # and owns the apply form shown on this page.
    from applications.views import apply_context

    context = job_page_context(job_id)
    context.update(apply_context(request, context["job"]))
    return render(request, "public/job_detail.html", context)


def not_found_page(request, exception):
    context = {"is_job": request.path.startswith("/jobs/")}
    return render(request, "404.html", context, status=404)


def server_error_page(request):
    # Rendered without the request: whatever failed may also break context processors.
    return HttpResponseServerError(loader.get_template("500.html").render())


def _staff_jobs_page(params) -> dict:
    """A hand-edited page number in the address bar falls back to the first page.

    A page past the end falls back too: an empty page would show the "No jobs yet"
    state while jobs exist, with no link back to them.
    """
    try:
        page = paginate(selectors.staff_jobs(), params)
    except Invalid:
        return paginate(selectors.staff_jobs(), {})
    if page["results"] or page["page"] == 1:
        return page
    return paginate(selectors.staff_jobs(), {"page_size": page["page_size"]})


@ensure_csrf_cookie
@staff_page_required(RECRUITER)
def recruiter_jobs_page(request):
    page = _staff_jobs_page(request.GET)
    now = clock.now_utc()
    jobs = page["results"]
    for job in jobs:
        job.can_reopen = rules.is_reopenable(job, now, job.hired)
    jobs_data = [
        {**data, "can_reopen": job.can_reopen}
        for job, data in zip(jobs, JobSerializer(jobs, many=True).data, strict=True)
    ]
    context = {
        "page": page,
        "jobs": jobs,
        "jobs_data": jobs_data,
        "employment_types": Job.EmploymentType.choices,
        **_page_links(page, request.GET),
    }
    return render(request, "recruiter/jobs.html", context)
