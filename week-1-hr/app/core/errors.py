"""One error body for every failure, following the SRS v1.1 error mapping table.

Body: {"status", "code", "message", "fields"?, "request_id", ...extra}. Services
raise the domain errors below; the DRF exception handler and the CSRF failure
view turn everything into that body. A 500 never carries a stack trace.
"""

import logging
from dataclasses import dataclass, field

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.db import DatabaseError, IntegrityError
from django.http import Http404, JsonResponse
from rest_framework import exceptions as drf
from rest_framework.response import Response

from core.logging import current_request_id

logger = logging.getLogger("core.errors")

INVALID_MESSAGE = "Some fields are invalid."
SERVER_ERROR_MESSAGE = "Something went wrong on our side. Please try again later."
LOCK_FAILURE_STATES = frozenset({"40P01", "55P03"})  # deadlock, lock timeout
CHECK_VIOLATION_STATE = "23514"

# Named database constraints whose violation is a normal, explainable conflict.
CONSTRAINT_CONFLICTS = {
    "one_application_per_person": ("duplicate_application", "You have already applied."),
    "no_interviewer_clash": ("interviewer_clash", "The interviewer is busy at that time."),
    "no_applicant_clash": ("applicant_clash", "The applicant has another interview then."),
    "one_open_offer": ("open_offer_exists", "This applicant already has an open offer."),
}
# CHECK constraints that guard a single input field; the rest name no field.
CHECK_FIELDS = {
    "job_openings_at_least_one": "openings",
    "job_salary_order": "salary_min",
    "offer_salary_not_negative": "salary",
}


class AppError(Exception):
    status = 500
    code = "server_error"
    default_message = SERVER_ERROR_MESSAGE

    def __init__(self, message: str | None = None, **extra):
        self.message = message or self.default_message
        self.extra = extra
        super().__init__(self.message)


class Invalid(AppError):
    """A rule that needs stored state failed for one field (422)."""

    status = 422
    code = "validation_error"
    default_message = INVALID_MESSAGE

    def __init__(self, field_name: str, message: str):
        super().__init__(INVALID_MESSAGE)
        self.fields = {field_name: [message]}


class Conflict(AppError):
    status = 409
    code = "conflict"
    default_message = "This change conflicts with the record's current state."


class NotFound(AppError):
    status = 404
    code = "not_found"
    default_message = "Not found."


class TryAgain(AppError):
    status = 409
    code = "try_again"
    default_message = "Another change was made at the same time. Please try again."


class Unavailable(AppError):
    status = 503
    code = "unavailable"
    default_message = "The service is not available right now."


class CsrfFailed(drf.PermissionDenied):
    default_code = "csrf_failed"


CSRF_MESSAGE = "The form has expired or did not come from this site. Reload the page and try again."


@dataclass
class Problem:
    status: int
    code: str
    message: str
    fields: dict | None = None
    extra: dict = field(default_factory=dict)


def error_body(problem: Problem) -> dict:
    body = {"status": problem.status, "code": problem.code, "message": problem.message}
    if problem.fields:
        body["fields"] = problem.fields
    body.update(problem.extra)
    body["request_id"] = current_request_id()
    return body


def _messages(value) -> list[str]:
    if isinstance(value, dict):
        return [message for item in value.values() for message in _messages(item)]
    if isinstance(value, list | tuple):
        return [message for item in value for message in _messages(item)]
    return [str(value)]


def _field_messages(detail) -> dict[str, list[str]]:
    if isinstance(detail, dict):
        return {str(name): _messages(value) for name, value in detail.items()}
    return {"non_field_errors": _messages(detail)}


def _sqlstate(exc: DatabaseError) -> str | None:
    return getattr(exc.__cause__, "sqlstate", None)


def _constraint_name(exc: DatabaseError) -> str | None:
    diag = getattr(exc.__cause__, "diag", None)
    return getattr(diag, "constraint_name", None)


def is_lock_failure(exc: BaseException) -> bool:
    return isinstance(exc, DatabaseError) and _sqlstate(exc) in LOCK_FAILURE_STATES


def _from_app_error(exc: AppError) -> Problem:
    return Problem(exc.status, exc.code, exc.message, getattr(exc, "fields", None), exc.extra)


def _from_validation(exc: drf.ValidationError) -> Problem:
    return Problem(422, "validation_error", INVALID_MESSAGE, _field_messages(exc.detail))


def _from_parse_error(_exc: drf.ParseError) -> Problem:
    fields = {"non_field_errors": ["The request body could not be read as JSON."]}
    return Problem(422, "validation_error", INVALID_MESSAGE, fields)


def _from_not_authenticated(exc: drf.APIException) -> Problem:
    if isinstance(exc, drf.AuthenticationFailed):
        return Problem(401, "not_authenticated", str(exc.detail))
    return Problem(401, "not_authenticated", "Sign in to continue.")


def _from_permission_denied(exc: Exception) -> Problem:
    if isinstance(exc, CsrfFailed):
        return Problem(403, "csrf_failed", CSRF_MESSAGE)
    return Problem(403, "forbidden", "You do not have permission to do this.")


def _from_not_found(_exc: Exception) -> Problem:
    return Problem(404, "not_found", "Not found.")


def _from_method_not_allowed(_exc: drf.MethodNotAllowed) -> Problem:
    return Problem(405, "method_not_allowed", "This method is not allowed here.")


def _from_unsupported_media_type(_exc: drf.UnsupportedMediaType) -> Problem:
    return Problem(415, "unsupported_media_type", "Send the request body as JSON.")


def _from_integrity_error(exc: IntegrityError) -> Problem | None:
    name = _constraint_name(exc)
    if name in CONSTRAINT_CONFLICTS:
        code, message = CONSTRAINT_CONFLICTS[name]
        return Problem(409, code, message)
    if _sqlstate(exc) == CHECK_VIOLATION_STATE:
        field_name = CHECK_FIELDS.get(name, "non_field_errors")
        return Problem(422, "validation_error", INVALID_MESSAGE, {field_name: ["Not allowed."]})
    return None


def _from_database_error(exc: DatabaseError) -> Problem | None:
    if is_lock_failure(exc):
        return _from_app_error(TryAgain())
    return None


def _from_other_api_exception(exc: drf.APIException) -> Problem:
    return Problem(exc.status_code, exc.default_code, str(exc.detail))


# Order matters: subclasses before their bases (IntegrityError before DatabaseError,
# the specific DRF errors before APIException).
_MAPPERS = (
    (AppError, _from_app_error),
    (drf.ValidationError, _from_validation),
    (drf.ParseError, _from_parse_error),
    ((drf.NotAuthenticated, drf.AuthenticationFailed), _from_not_authenticated),
    ((drf.PermissionDenied, DjangoPermissionDenied), _from_permission_denied),
    ((drf.NotFound, Http404), _from_not_found),
    (drf.MethodNotAllowed, _from_method_not_allowed),
    (drf.UnsupportedMediaType, _from_unsupported_media_type),
    (IntegrityError, _from_integrity_error),
    (DatabaseError, _from_database_error),
    (drf.APIException, _from_other_api_exception),
)


def to_problem(exc: Exception) -> Problem | None:
    """Map an exception to its row in the error table; None means an unexpected error."""
    for types, mapper in _MAPPERS:
        if isinstance(exc, types):
            return mapper(exc)
    return None


def _server_error(exc: Exception, request) -> Response:
    logger.error(
        "server_error",
        extra={"error_type": type(exc).__name__, "path": getattr(request, "path", "")},
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    response = Response(error_body(Problem(500, "server_error", SERVER_ERROR_MESSAGE)), status=500)
    # Already logged above with the request id; stops Django logging it a second time.
    response._has_been_logged = True
    return response


def exception_handler(exc: Exception, context: dict) -> Response:
    """DRF exception handler: every exception becomes the shared error body."""
    problem = to_problem(exc)
    if problem is None:
        return _server_error(exc, context.get("request"))
    headers = {}
    if problem.status == 401:
        headers["WWW-Authenticate"] = getattr(exc, "auth_header", None) or "Session"
    return Response(error_body(problem), status=problem.status, headers=headers)


def csrf_failure(request, reason: str = "") -> JsonResponse:
    """Django's CSRF failure view: the same 403 body as the API (BR2.3)."""
    return JsonResponse(error_body(Problem(403, "csrf_failed", CSRF_MESSAGE)), status=403)
