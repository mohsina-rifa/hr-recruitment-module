"""The public apply endpoint (anonymous, CSRF-checked, multipart) and the recruiter's
applicant endpoints: list, read, move, history and CV download (u4-pipeline-screen)."""

import logging

from django.http import FileResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from applications import rules, selectors
from applications.cv import cv_storage
from applications.serializers import (
    SORTS,
    ApplicantPageSerializer,
    ApplicantRowSerializer,
    ApplicationCreatedSerializer,
    ApplySerializer,
    HistoryEntrySerializer,
    HistoryPageSerializer,
    MoveConflictSerializer,
    MoveRequestSerializer,
    parse_applicant_query,
)
from applications.services import ApplyService, PipelineService, log_apply, log_move
from core import time as clock
from core.auth import CsrfChecked, IsRecruiter, RoleBeforeCsrf
from core.errors import CsrfFailed, NotFound
from core.pagination import paginate, paginate_or_first
from core.schema import error_responses

cv_logger = logging.getLogger("applications.cv")

CV_DOWNLOAD_EVENT = "application.cv_download"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
CV_CONTENT_TYPES = {"pdf": "application/pdf", "docx": DOCX_TYPE}
PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 1"),
    OpenApiParameter("page_size", int, description="Entries per page, 1 to 100 (default 20)"),
]
LIST_PARAMETERS = [
    OpenApiParameter("job", int, description="Only this job's applicants"),
    OpenApiParameter("step", str, enum=rules.STEPS, description="Only applicants at this step"),
    OpenApiParameter("sort", str, enum=SORTS, description="By applied date (default newest)"),
    *PAGE_PARAMETERS,
]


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


def applicant_page(params) -> dict:
    """The applicants list answer: one page of rows, the step counts and their total.

    The counts follow the job filter only, never the step filter or the page (BR4.4).
    """
    query = parse_applicant_query(params)
    page = paginate_or_first(selectors.applicant_rows(query), params)
    counts = selectors.step_counts(query.get("job"))
    return {**page, "counts": counts, "total": sum(counts.values())}


class ApplicationListView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="applications_list",
        parameters=LIST_PARAMETERS,
        responses={200: ApplicantPageSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        page = applicant_page(request.query_params)
        rows = ApplicantRowSerializer(page["results"], many=True).data
        return Response({**page, "results": rows})


class ApplicationDetailView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="applications_read",
        responses={200: ApplicantRowSerializer, **error_responses(401, 403, 404)},
    )
    def get(self, request, application_id):
        return Response(ApplicantRowSerializer(selectors.get_application(application_id)).data)


class ApplicationMoveView(RoleBeforeCsrf, APIView):
    def check_permissions(self, request):
        try:
            super().check_permissions(request)
        except CsrfFailed:
            log_move(self.kwargs["application_id"], request.user.id, None, None, "csrf_failed")
            raise

    @extend_schema(
        operation_id="applications_move",
        request=MoveRequestSerializer,
        responses={
            200: ApplicantRowSerializer,
            **error_responses(401, 403, 404, 422),
            409: OpenApiResponse(
                MoveConflictSerializer,
                description="Refused move or stale version (with current_step and "
                "allowed_moves), or try_again",
            ),
        },
    )
    def post(self, request, application_id):
        # A body that is not a JSON object has no fields; each is then reported as missing.
        data = request.data if isinstance(request.data, dict) else {}
        application = PipelineService.move(
            application_id,
            request.user,
            clock.now_utc(),
            data.get("to_step"),
            data.get("reason"),
            data.get("version"),
        )
        return Response(ApplicantRowSerializer(application).data)


class ApplicationHistoryView(APIView):
    """Read only: no method here changes or deletes a history entry (405, AC4.7.3)."""

    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="applications_history",
        parameters=PAGE_PARAMETERS,
        responses={200: HistoryPageSerializer, **error_responses(401, 403, 404, 422)},
    )
    def get(self, request, application_id):
        selectors.get_application(application_id)
        page = paginate(selectors.history_for(application_id), request.query_params)
        entries = HistoryEntrySerializer(page["results"], many=True).data
        return Response({**page, "results": entries})


def log_cv_download(application_id: int, recruiter_id: int, result: str) -> None:
    """Ids and the result only, never the applicant's name, email or file name (NFR6.9)."""
    cv_logger.info(
        CV_DOWNLOAD_EVENT,
        extra={"application_id": application_id, "recruiter_id": recruiter_id, "result": result},
    )


class ApplicationCvView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="applications_cv",
        responses={
            (200, CV_CONTENT_TYPES["pdf"]): OpenApiResponse(
                OpenApiTypes.BINARY, description="The CV as an attachment"
            ),
            (200, DOCX_TYPE): OpenApiResponse(
                OpenApiTypes.BINARY, description="The CV as an attachment"
            ),
            **error_responses(401, 403, 404),
        },
    )
    def get(self, request, application_id):
        application = selectors.get_application(application_id)
        try:
            # cv_file is the name generated at apply time, never anything from this request.
            handle = cv_storage().open(application.cv_file, "rb")
        except FileNotFoundError:
            log_cv_download(application_id, request.user.id, "missing")
            raise NotFound() from None
        response = FileResponse(
            handle,
            as_attachment=True,
            filename=application.cv_original_name,
            content_type=CV_CONTENT_TYPES[application.cv_type],
        )
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        log_cv_download(application_id, request.user.id, "sent")
        return response
