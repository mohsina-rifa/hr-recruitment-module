"""The apply form on the public job page, for browsers without JavaScript (W2).

The form posts to /jobs/{id}/apply, which runs the same ApplyService as the API. Success
redirects (303) to the job page, which shows the confirmation once; a refusal shows the
job page again with the refusal's own status, the answers kept and each message beside
its field (BR5.2-BR5.4).
"""

from django.db import DatabaseError
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_POST
from rest_framework.exceptions import APIException

from applications import rules
from applications.middleware import TOO_LARGE, TOO_LARGE_MARK
from applications.services import ApplyService, log_apply
from core import time as clock
from core.errors import AppError, Problem, to_problem
from jobs.views import job_page_context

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
