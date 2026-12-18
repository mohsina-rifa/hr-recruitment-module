"""The interview endpoints (contract C1, u5-interviews): the recruiter's list, schedule,
reschedule and cancel; the interviewer list; and the interviewer's own list, detail and
complete. No endpoint deletes an interview (405, NFR12.16)."""

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.exceptions import NotAuthenticated, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from core import time as clock
from core.auth import INTERVIEWER, CsrfChecked, IsInterviewer, IsRecruiter, RoleBeforeCsrf
from core.errors import CsrfFailed
from core.pagination import paginate_or_first
from core.schema import error_responses
from interviews import selectors
from interviews.models import Interview
from interviews.serializers import (
    CancelSerializer,
    CompleteSerializer,
    InterviewerListSerializer,
    InterviewerSerializer,
    InterviewPageSerializer,
    InterviewSerializer,
    RescheduleSerializer,
    ScheduleSerializer,
    UsersQuerySerializer,
    parse_interview_query,
)
from interviews.services import (
    CANCEL_EVENT,
    COMPLETE_EVENT,
    RESCHEDULE_EVENT,
    SCHEDULE_EVENT,
    InterviewService,
    log_event,
)

PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 1"),
    OpenApiParameter("page_size", int, description="Interviews per page, 1 to 100 (default 20)"),
]
LIST_PARAMETERS = [
    OpenApiParameter(
        "status", str, enum=Interview.Status.values, description="Only interviews in this status"
    ),
    OpenApiParameter("interviewer", int, description="Only this interviewer's interviews"),
    *PAGE_PARAMETERS,
]
WRITE_ERRORS = error_responses(401, 403, 404, 409, 422)


def interview_page(rows, params) -> dict:
    """One page of interviews as the API writes it; a page past the end shows page 1."""
    page = paginate_or_first(rows, params)
    return {**page, "results": InterviewSerializer(page["results"], many=True).data}


def _refusal(exc: Exception) -> str:
    if isinstance(exc, CsrfFailed):
        return "csrf_failed"
    return "not_authenticated" if isinstance(exc, NotAuthenticated) else "forbidden"


class RefusalLogged:
    """View mixin: a write refused before the service runs (401, 403, csrf_failed) is logged
    under the service's own event, so every outcome of a write has one line (NFR6.11)."""

    log_events: dict[str, str] = {}

    def check_permissions(self, request):
        try:
            super().check_permissions(request)
        except (NotAuthenticated, PermissionDenied) as exc:
            event = self.log_events.get(request.method)
            if event is not None:
                ids = {"interview_id": self.kwargs.get("interview_id"), "actor_id": request.user.id}
                log_event(event, _refusal(exc), ids)
            raise


class InterviewListCreateView(RefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": SCHEDULE_EVENT}

    @extend_schema(
        operation_id="interviews_list",
        parameters=LIST_PARAMETERS,
        responses={200: InterviewPageSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        query = parse_interview_query(request.query_params)
        return Response(interview_page(selectors.recruiter_list(query), request.query_params))

    @extend_schema(
        operation_id="interviews_schedule",
        request=ScheduleSerializer,
        responses={201: InterviewSerializer, **WRITE_ERRORS},
    )
    def post(self, request):
        interview = InterviewService.schedule(request.user, clock.now_utc(), request.data)
        return Response(InterviewSerializer(interview).data, status=201)


class InterviewDetailView(RefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"PATCH": RESCHEDULE_EVENT}

    @extend_schema(
        operation_id="interviews_reschedule",
        request=RescheduleSerializer,
        responses={200: InterviewSerializer, **WRITE_ERRORS},
    )
    def patch(self, request, interview_id):
        interview = InterviewService.reschedule(interview_id, request.user, request.data)
        return Response(InterviewSerializer(interview).data)


class InterviewCancelView(RefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": CANCEL_EVENT}

    @extend_schema(
        operation_id="interviews_cancel",
        request=CancelSerializer,
        responses={200: InterviewSerializer, **WRITE_ERRORS},
    )
    def post(self, request, interview_id):
        interview = InterviewService.cancel(
            interview_id, request.user, clock.now_utc(), request.data
        )
        return Response(InterviewSerializer(interview).data)


class InterviewerListView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="users_list",
        parameters=[OpenApiParameter("role", str, enum=[INTERVIEWER], required=True)],
        responses={200: InterviewerListSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        role = request.query_params.get("role")
        query = UsersQuerySerializer(data={} if role is None else {"role": role})
        if not query.is_valid():
            raise ValidationError(query.errors)
        rows = InterviewerSerializer(selectors.interviewers(), many=True).data
        return Response({"results": rows})


class MyInterviewListView(APIView):
    permission_classes = [IsInterviewer]

    @extend_schema(
        operation_id="my_interviews_list",
        parameters=PAGE_PARAMETERS,
        responses={200: InterviewPageSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        return Response(interview_page(selectors.mine(request.user), request.query_params))


class MyInterviewDetailView(APIView):
    permission_classes = [IsInterviewer]

    @extend_schema(
        operation_id="my_interviews_read",
        responses={200: InterviewSerializer, **error_responses(401, 403, 404)},
    )
    def get(self, request, interview_id):
        interview = selectors.get_mine(request.user, interview_id)
        return Response(InterviewSerializer(interview).data)


class MyInterviewCompleteView(RefusalLogged, APIView):
    # The role before CSRF, as for the recruiter writes: 401, 403, then csrf_failed.
    csrf_after_role = True
    permission_classes = [IsInterviewer, CsrfChecked]
    log_events = {"POST": COMPLETE_EVENT}

    @extend_schema(
        operation_id="my_interviews_complete",
        request=CompleteSerializer,
        responses={200: InterviewSerializer, **WRITE_ERRORS},
    )
    def post(self, request, interview_id):
        interview = InterviewService.complete(
            interview_id, request.user, clock.now_utc(), request.data
        )
        return Response(InterviewSerializer(interview).data)
