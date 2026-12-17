"""Recruiter job endpoints: thin views that validate, call a service and answer."""

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from core import time as clock
from core.auth import IsRecruiter
from core.pagination import paginate
from core.schema import error_responses
from jobs import selectors, services
from jobs.serializers import JobPageSerializer, JobSerializer

PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 1"),
    OpenApiParameter("page_size", int, description="Jobs per page, 1 to 100 (default 20)"),
]


class JobListCreateView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="jobs_list",
        parameters=PAGE_PARAMETERS,
        responses={200: JobPageSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        page = paginate(selectors.staff_jobs(), request.query_params)
        return Response({**page, "results": JobSerializer(page["results"], many=True).data})

    @extend_schema(
        operation_id="jobs_create",
        request=JobSerializer,
        responses={201: JobSerializer, **error_responses(401, 403, 422)},
    )
    def post(self, request):
        data = JobSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        job = services.create_job(data=data.validated_data, now=clock.now_utc())
        return Response(JobSerializer(job).data, status=201)


class JobDetailView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="jobs_read", responses={200: JobSerializer, **error_responses(401, 403, 404)}
    )
    def get(self, request, job_id):
        return Response(JobSerializer(selectors.get_job(job_id)).data)

    @extend_schema(
        operation_id="jobs_edit",
        request=JobSerializer(partial=True),
        responses={200: JobSerializer, **error_responses(401, 403, 404, 422)},
    )
    def patch(self, request, job_id):
        data = JobSerializer(selectors.get_job(job_id), data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        job = services.edit_job(job_id=job_id, changes=data.validated_data, now=clock.now_utc())
        return Response(JobSerializer(job).data)


class JobPublishView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="jobs_publish",
        request=None,
        responses={200: JobSerializer, **error_responses(401, 403, 404, 409, 422)},
    )
    def post(self, request, job_id):
        job = services.publish_job(job_id=job_id, actor=request.user, now=clock.now_utc())
        return Response(JobSerializer(job).data)
