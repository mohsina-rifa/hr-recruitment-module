"""The public apply endpoint: anonymous, CSRF-checked, multipart."""

from drf_spectacular.utils import extend_schema
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from applications.serializers import ApplicationCreatedSerializer, ApplySerializer
from applications.services import ApplyService, log_apply
from core import time as clock
from core.auth import CsrfChecked
from core.errors import CsrfFailed
from core.schema import error_responses


class ApplyView(APIView):
    authentication_classes = []
    permission_classes = [CsrfChecked]
    # The project default is JSON only; a CV can only arrive in a multipart body.
    parser_classes = [MultiPartParser]

    def check_permissions(self, request):
        try:
            super().check_permissions(request)
        except CsrfFailed:
            log_apply(self.kwargs["job_id"], "csrf_failed")
            raise

    @extend_schema(
        operation_id="public_applications_create",
        request=ApplySerializer,
        responses={201: ApplicationCreatedSerializer, **error_responses(403, 404, 409, 422)},
    )
    def post(self, request, job_id):
        application = ApplyService.apply(
            job_id,
            request.data.get("full_name"),
            request.data.get("email"),
            request.data.get("cv"),
            clock.now_utc(),
        )
        return Response(ApplicationCreatedSerializer(application).data, status=201)
