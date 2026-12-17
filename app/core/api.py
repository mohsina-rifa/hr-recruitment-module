"""Health endpoint: tells Compose and the person whether the database answers (BR1.5)."""

import logging

from django.db import DatabaseError, connection
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.errors import Unavailable
from core.schema import error_responses

logger = logging.getLogger("core.health")


def database_answers() -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")


class HealthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="health",
        responses={
            200: inline_serializer("Health", {"status": serializers.CharField()}),
            **error_responses(503),
        },
    )
    def get(self, request):
        try:
            database_answers()
        except DatabaseError as exc:
            # The cause stays in the log as a type only; the answer has no details.
            logger.warning("health.database_unavailable", extra={"error_type": type(exc).__name__})
            raise Unavailable() from exc
        return Response({"status": "ok"})
