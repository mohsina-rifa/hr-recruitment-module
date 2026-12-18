"""Pages owned by Applications.

The apply form on the public job page, for browsers without JavaScript (W2): the form posts
to /jobs/{id}/apply, which runs the same ApplyService as the API. Success redirects (303)
to the job page, which shows the confirmation once; a refusal shows the job page again
with the refusal's own status, the answers kept and each message beside its field
(BR5.2-BR5.4).

The recruiter's applicants page (u4 W5): complete when it arrives, so the list, filters
and pager work as links and a GET form with JavaScript off; applicants-panel.js adds
fetching, the Move dialog and the history panel.
"""

from django.db import DatabaseError
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt, csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework.exceptions import APIException, ValidationError

from applications import rules, selectors
from applications.api import applicant_page
from applications.middleware import TOO_LARGE, TOO_LARGE_MARK
from applications.models import Application
from applications.serializers import SORTS, ApplicantRowSerializer
from applications.services import ApplyService, log_apply
from core import time as clock
from core.auth import RECRUITER, staff_page_required
from core.errors import AppError, Problem, to_problem
from core.pagination import page_links
from core.time import dhaka_date
from jobs.views import job_page_context

FILTER_ERROR = "Some filters are not valid. Clear the filters to see every applicant."
SORT_LABELS = {"newest": "Newest first", "oldest": "Oldest first"}

APPLIED_SESSION_KEY = "applied_job_id"
FIELDS = ("full_name", "email", "cv")
# The form's own wording for refusals that are not about one field.
FORM_MESSAGES = {
    "duplicate_application": rules.DUPLICATE_MESSAGE,
    "conflict": rules.CLOSED_MESSAGE,
}


def form_state(values: dict | None = None, problem: Problem | None = None) -> dict:
    """What the apply form shows: the answers, a message per field and the summary."""
    errors, message = {}, ""
    if problem is not None:
        fields = problem.fields or {}
        errors = {name: " ".join(fields[name]) for name in FIELDS if name in fields}
        others = [text for name, texts in fields.items() if name not in FIELDS for text in texts]
        message = FORM_MESSAGES.get(problem.code) or " ".join(others) or problem.message
    return {
        "values": values or {},
        "errors": errors,
        "message": message,
        # In form order, so the summary and the focus start at the same field.
        "links": [(name, errors[name]) for name in FIELDS if name in errors],
        "first_error": next((name for name in FIELDS if name in errors), None),
        # Read by the form script, so it starts from what the server showed.
        "script_state": {"errors": errors, "message": message},
    }


def apply_context(request, job) -> dict:
    """The apply area of a plain job page visit: the confirmation once after a success."""
    return {
        "applied": request.session.pop(APPLIED_SESSION_KEY, None) == job.id,
        "apply": form_state(),
    }


def _page_with_errors(request, job_id: int, values: dict, problem: Problem):
    context = job_page_context(job_id)
    context["apply"] = form_state(values, problem)
    return render(request, "public/job_detail.html", context, status=problem.status)


@csrf_protect
def _apply_checked(request, job_id: int):
    values = {name: request.POST.get(name, "") for name in ("full_name", "email")}
    try:
        ApplyService.apply(
            job_id, values["full_name"], values["email"], request.FILES.get("cv"), clock.now_utc()
        )
    except (AppError, APIException, DatabaseError) as exc:
        problem = to_problem(exc)
        if problem is None:
            raise
        if problem.status == 404:
            raise Http404 from None
        return _page_with_errors(request, job_id, values, problem)
    request.session[APPLIED_SESSION_KEY] = job_id
    response = redirect("job-page", job_id=job_id)
    # 303, so a reload of the job page never sends the form again.
    response.status_code = 303
    return response


# The CSRF check is not skipped: it runs in _apply_checked, after the size check, because
# checking it would mean reading a body that is refused for its size (NFR5.16). A refused
# body writes nothing.
@csrf_exempt
@require_POST
def apply_page(request, job_id: int):
    if getattr(request, TOO_LARGE_MARK, False):
        log_apply(job_id, TOO_LARGE.code)
        return _page_with_errors(request, job_id, {}, TOO_LARGE)
    return _apply_checked(request, job_id)


def _dhaka_day(instant) -> str:
    """An instant as its Dhaka calendar day, e.g. "15 Jun 2026" (BR3.2)."""
    day = dhaka_date(instant)
    return f"{day.day} {day:%b %Y}"


def _applicants_context(params) -> dict:
    page = applicant_page(params)
    rows = page["results"]
    for row in rows:
        row.applied_text = _dhaka_day(row.created_at)
    counts = page["counts"]
    return {
        "page": page,
        "rows": rows,
        "counts": [(step, label, counts[step]) for step, label in Application.Step.choices],
        "total": page["total"],
        # The script starts from exactly what the server showed (filters come from the link).
        "panel_data": {
            "rows": ApplicantRowSerializer(rows, many=True).data,
            "counts": counts,
            "total": page["total"],
            "paging": {key: page[key] for key in ("count", "page", "page_size")},
        },
        **page_links(page, params),
    }


@ensure_csrf_cookie
@staff_page_required(RECRUITER)
def recruiter_applicants_page(request):
    context = {
        "values": request.GET,
        "job_choices": selectors.job_choices(),
        "step_choices": Application.Step.choices,
        "sort_choices": [(sort, SORT_LABELS[sort]) for sort in SORTS],
    }
    try:
        context.update(_applicants_context(request.GET))
    except ValidationError:
        context.update(
            filter_error=FILTER_ERROR,
            rows=[],
            panel_data={"rows": [], "counts": {}, "total": 0, "paging": {}},
        )
        return render(request, "recruiter/applicants.html", context, status=422)
    return render(request, "recruiter/applicants.html", context)
