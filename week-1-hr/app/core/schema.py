"""OpenAPI pieces shared by every area: the session scheme and the error body."""

from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.utils import OpenApiResponse
from rest_framework import serializers


class SessionAuthScheme(OpenApiAuthenticationExtension):
    target_class = "core.auth.SessionAuth"
    name = "session"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "cookie", "name": settings.SESSION_COOKIE_NAME}


class ErrorSerializer(serializers.Serializer):
    """Describes the shared error body in the schema; never used to build a response."""

    status = serializers.IntegerField()
    code = serializers.CharField()
    message = serializers.CharField()
    request_id = serializers.CharField()


# `fields` is a reserved attribute on DRF serializers, so the error body's
# `fields` member is added to the declared fields directly.
ErrorSerializer._declared_fields["fields"] = serializers.DictField(
    child=serializers.ListField(child=serializers.CharField()), required=False
)

ERROR_DESCRIPTIONS = {
    401: "Not signed in",
    403: "Wrong role or missing CSRF token",
    404: "Not found",
    409: "Conflict with the current state",
    422: "Invalid input; `fields` names each field",
    503: "Database unavailable",
}


def error_responses(*statuses: int) -> dict:
    return {
        status: OpenApiResponse(ErrorSerializer, description=ERROR_DESCRIPTIONS[status])
        for status in statuses
    }
