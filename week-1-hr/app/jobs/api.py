"""Job endpoints: thin views that validate, call a service or selector, and answer."""

import logging

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core import time as clock
from core.auth import IsRecruiter, RoleBeforeCsrf
from core.errors import AppError, to_problem
from core.pagination import paginate
from core.schema import error_responses
from jobs import filters, selectors, services
from jobs.models import Job
from jobs.serializers import (
    JobPageSerializer,
    JobSerializer,
    PublicJobPageSerializer,
    PublicJobSerializer,
    ReopenSerializer,
)

logger = logging.getLogger("jobs.api")

PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 1"),
    OpenApiParameter("page_size", int, description="Jobs per page, 1 to 100 (default 20)"),
]
SEARCH_PARAMETERS = [
    OpenApiParameter("q", str, description="Keyword in the title or description, at most 100"),
    OpenApiParameter("department", str, description="Department, exact match ignoring case"),
    OpenApiParameter("location", str, description="Location, exact match ignoring case"),
    OpenApiParameter("employment_type", str, enum=Job.EmploymentType.values),
    OpenApiParameter("salary_min", int, description="Keep jobs paying at least this (BDT)"),
    OpenApiParameter("salary_max", int, description="Keep jobs starting at most at this (BDT)"),
    OpenApiParameter("ordering", str, enum=[filters.NEWEST_FIRST]),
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


def _logged(event: str, job_id: int, action) -> Job:
    """Run a state change and log its event with the job id and the answer's status."""
    try:
        job = action()
    except (AppError, APIException) as exc:
        # The status the error handler will answer with, e.g. 422 for a ValidationError.
        logger.info(event, extra={"job_id": job_id, "result": to_problem(exc).status})
        raise
    logger.info(event, extra={"job_id": job_id, "result": 200})
    return job


class JobCloseView(RoleBeforeCsrf, APIView):
    @extend_schema(
        operation_id="jobs_close",
        request=None,
        responses={200: JobSerializer, **error_responses(401, 403, 404, 409)},
    )
    def post(self, request, job_id):
        job = _logged(
            "job.closed",
            job_id,
            lambda: services.close_job(job_id=job_id, actor=request.user, now=clock.now_utc()),
        )
        return Response(JobSerializer(job).data)


class JobReopenView(RoleBeforeCsrf, APIView):
    @extend_schema(
        operation_id="jobs_reopen",
        request=ReopenSerializer,
        responses={200: JobSerializer, **error_responses(401, 403, 404, 409, 422)},
    )
    def post(self, request, job_id):
        body = ReopenSerializer(data=request.data)
        now = clock.now_utc()

        def reopen():
            if not body.is_valid():
                services.check_reopenable(job_id=job_id, now=now)
                raise ValidationError(body.errors)
            return services.reopen_job(
                job_id=job_id,
                actor=request.user,
                deadline=body.validated_data["deadline"],
                openings=body.validated_data.get("openings"),
                now=now,
            )

        job = _logged("job.reopened", job_id, reopen)
        return Response(JobSerializer(job).data)


class PublicJobListView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="public_jobs_list",
        parameters=[*SEARCH_PARAMETERS, *PAGE_PARAMETERS],
        responses={200: PublicJobPageSerializer, **error_responses(422)},
    )
    def get(self, request):
        now = clock.now_utc()
        query = filters.parse_public_query(request.query_params)
        page = paginate(filters.search_public_jobs(now, query.search), request.query_params)
        jobs = selectors.attach_open_state(page["results"], now)
        return Response({**page, "results": PublicJobSerializer(jobs, many=True).data})


class PublicJobDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="public_jobs_read",
        responses={200: PublicJobSerializer, **error_responses(404)},
    )
    def get(self, request, job_id):
        now = clock.now_utc()
        [job] = selectors.attach_open_state([selectors.get_public_job(job_id)], now)
        return Response(PublicJobSerializer(job).data)
