"""One API error handler (security-design S1.8; contract section 6).

Every error body has the shape {"error": {"code", "message", ...}}. An unexpected
exception returns a generic 500 and logs only the exception class and the path,
never the message, the stack trace or any personal data (BR1.7, BR1.8).
"""

import logging

from rest_framework import exceptions as drf_exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("crm.api")

GENERIC_SERVER_MESSAGE = "Something went wrong. Please try again."


class ApiError(Exception):
    status_code = 400
    code = "validation_error"
    default_message = "The request could not be processed."

    def __init__(self, message: str | None = None, *, fields=None, conflicts=None):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message
        self.fields = fields
        self.conflicts = conflicts


class Unauthorized(ApiError):
    status_code = 401
    code = "unauthorized"
    default_message = "Sign in is required."


class Forbidden(ApiError):
    status_code = 403
    code = "forbidden"
    default_message = "Your role is not allowed to do this."


class NotFound(ApiError):
    status_code = 404
    code = "not_found"
    default_message = "Not found."


class Conflict(ApiError):
    status_code = 409
    code = "conflict"
    default_message = "The request conflicts with current data."


class ValidationFailed(ApiError):
    status_code = 422
    code = "validation_error"
    default_message = "Some fields are not valid."


def error_body(code: str, message: str, fields=None, conflicts=None) -> dict:
    error = {"code": code, "message": message}
    if fields is not None:
        error["fields"] = fields
    if conflicts is not None:
        error["conflicts"] = conflicts
    return {"error": error}


def _fields_from_drf(detail) -> dict[str, str]:
    if isinstance(detail, dict):
        fields = {}
        for key, value in detail.items():
            first = value[0] if isinstance(value, list) and value else value
            fields[str(key)] = str(first)
        return fields
    return {"request": str(detail)}


def api_exception_handler(exc, context):
    if isinstance(exc, ApiError):
        return Response(
            error_body(exc.code, exc.message, exc.fields, exc.conflicts),
            status=exc.status_code,
        )

    if isinstance(exc, drf_exceptions.ValidationError):
        fields = _fields_from_drf(exc.detail)
        return Response(
            error_body("validation_error", ValidationFailed.default_message, fields=fields),
            status=422,
        )

    if isinstance(exc, drf_exceptions.ParseError):
        return Response(
            error_body(
                "validation_error",
                ValidationFailed.default_message,
                fields={"request": "The body is not valid JSON."},
            ),
            status=422,
        )

    if isinstance(exc, drf_exceptions.NotAuthenticated | drf_exceptions.AuthenticationFailed):
        return Response(error_body("unauthorized", Unauthorized.default_message), status=401)

    # Raised by the CSRF check for a signed-in request that lacks a valid token.
    if isinstance(exc, drf_exceptions.PermissionDenied):
        return Response(
            error_body("forbidden", "The request could not be verified. Reload the page."),
            status=403,
        )

    if isinstance(exc, drf_exceptions.MethodNotAllowed | drf_exceptions.NotFound):
        response = drf_exception_handler(exc, context)
        if response is not None:
            code = "not_found" if isinstance(exc, drf_exceptions.NotFound) else "method_not_allowed"
            return Response(error_body(code, str(exc.detail)), status=response.status_code)

    logger.error(
        "unhandled error type=%s path=%s",
        type(exc).__name__,
        getattr(context.get("request"), "path", "unknown"),
    )
    return Response(
        error_body("server_error", GENERIC_SERVER_MESSAGE),
        status=500,
    )
