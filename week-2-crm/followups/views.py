"""Follow-up endpoints (contract C3). Check order: sign-in 401, role 403, lead or follow-up 404,
then input 422 or the lock and the 409 status check, as the rules in services.py require.
"""

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Role
from accounts.permissions import require_owner, require_role, require_signed_in
from accounts.serializers import ErrorResponseSerializer
from crm.api_errors import NotFound
from crm.paging import paginate
from followups import services
from followups.models import FollowUp
from followups.serializers import (
    FollowUpCancelSerializer,
    FollowUpDoneSerializer,
    FollowUpInSerializer,
    FollowUpPageSerializer,
    FollowUpRescheduleSerializer,
    FollowUpSerializer,
    WorklistSerializer,
)
from followups.worklist import build_worklist
from leads import queries

LEAD_ID = OpenApiParameter("lead_id", int, OpenApiParameter.PATH)
FOLLOW_UP_ID = OpenApiParameter("follow_up_id", int, OpenApiParameter.PATH)
PAGE = OpenApiParameter("page", int, OpenApiParameter.QUERY, description="Starts at 1.")


def _error(description):
    return OpenApiResponse(ErrorResponseSerializer, description=description)


def _numeric_id(raw: str) -> int:
    """An id that is not a whole number is a record that does not exist."""
    if not raw.isdecimal():
        raise NotFound()
    return int(raw)


def _body(request) -> dict:
    return request.data if isinstance(request.data, dict) else {}


def _visible_lead(user, lead_id: int):
    lead = queries.find_lead(lead_id)
    if lead is None:
        raise NotFound()
    require_owner(user, lead)
    return lead


def _owned_follow_up(user, follow_up_id: int) -> FollowUp:
    follow_up = FollowUp.objects.filter(pk=follow_up_id).first()
    if follow_up is None:
        raise NotFound()
    require_owner(user, follow_up)
    return follow_up


class WorklistView(APIView):
    @extend_schema(
        operation_id="worklist_get",
        parameters=[PAGE],
        responses={
            200: WorklistSerializer,
            401: _error("Not signed in."),
            403: _error("Not a salesperson; a manager has no personal worklist."),
            422: _error("Bad page value; the error names page."),
        },
    )
    def get(self, request):
        user = require_role(request.user, Role.SALESPERSON)
        worklist = build_worklist(user.pk, request.query_params.get("page"))
        return Response(WorklistSerializer(worklist).data)


class LeadFollowUpsView(APIView):
    @extend_schema(
        operation_id="lead_follow_ups_list",
        parameters=[LEAD_ID, PAGE],
        responses={
            200: FollowUpPageSerializer,
            401: _error("Not signed in."),
            404: _error("No such lead, or not visible to this user."),
            422: _error("Bad page value; the error names page."),
        },
    )
    def get(self, request, lead_id):
        user = require_signed_in(request.user)
        lead = _visible_lead(user, _numeric_id(lead_id))
        queryset = FollowUp.objects.filter(lead=lead).select_related("owner")
        page = paginate(queryset, request.query_params.get("page"))
        page["results"] = FollowUpSerializer(page["results"], many=True).data
        return Response(page)

    @extend_schema(
        operation_id="lead_follow_ups_plan",
        parameters=[LEAD_ID],
        request=FollowUpInSerializer,
        responses={
            201: FollowUpSerializer,
            401: _error("Not signed in."),
            403: _error("Not a salesperson; nothing is planned."),
            404: _error("No such lead, or the lead belongs to another salesperson."),
            409: _error("A Planned follow-up of this owner has the same date and minute."),
            422: _error("A bad field, or a time at or before the current Dhaka minute."),
        },
    )
    def post(self, request, lead_id):
        user = require_role(request.user, Role.SALESPERSON)
        lead_id = _numeric_id(lead_id)
        _visible_lead(user, lead_id)
        follow_up = services.plan_follow_up(user, lead_id, _body(request))
        return Response(FollowUpSerializer(follow_up).data, status=status.HTTP_201_CREATED)


class FollowUpDoneView(APIView):
    @extend_schema(
        operation_id="follow_up_done",
        parameters=[FOLLOW_UP_ID],
        request=FollowUpDoneSerializer,
        responses={
            200: FollowUpSerializer,
            401: _error("Not signed in."),
            403: _error("Not a salesperson."),
            404: _error("No such follow-up, or not the owner."),
            409: _error("The follow-up is already Done or Cancelled."),
            422: _error("Empty or too long outcome; the error names outcome."),
        },
    )
    def post(self, request, follow_up_id):
        user = require_role(request.user, Role.SALESPERSON)
        follow_up = _owned_follow_up(user, _numeric_id(follow_up_id))
        follow_up = services.mark_done(user, follow_up.pk, _body(request).get("outcome"))
        return Response(FollowUpSerializer(follow_up).data)


class FollowUpCancelView(APIView):
    @extend_schema(
        operation_id="follow_up_cancel",
        parameters=[FOLLOW_UP_ID],
        request=FollowUpCancelSerializer,
        responses={
            200: FollowUpSerializer,
            401: _error("Not signed in."),
            403: _error("Not a salesperson."),
            404: _error("No such follow-up, or not the owner."),
            409: _error("The follow-up is already Done or Cancelled."),
            422: _error("Empty or too long reason; the error names reason."),
        },
    )
    def post(self, request, follow_up_id):
        user = require_role(request.user, Role.SALESPERSON)
        follow_up = _owned_follow_up(user, _numeric_id(follow_up_id))
        follow_up = services.cancel_follow_up(user, follow_up.pk, _body(request).get("reason"))
        return Response(FollowUpSerializer(follow_up).data)


class FollowUpRescheduleView(APIView):
    @extend_schema(
        operation_id="follow_up_reschedule",
        parameters=[FOLLOW_UP_ID],
        request=FollowUpRescheduleSerializer,
        responses={
            200: FollowUpSerializer,
            401: _error("Not signed in."),
            403: _error("Not a salesperson."),
            404: _error("No such follow-up, or not the owner."),
            409: _error("Locked, or a clash with another Planned follow-up."),
            422: _error("A bad date or time, or a time at or before the current Dhaka minute."),
        },
    )
    def post(self, request, follow_up_id):
        user = require_role(request.user, Role.SALESPERSON)
        follow_up = _owned_follow_up(user, _numeric_id(follow_up_id))
        follow_up = services.reschedule_follow_up(user, follow_up.pk, _body(request))
        return Response(FollowUpSerializer(follow_up).data)
