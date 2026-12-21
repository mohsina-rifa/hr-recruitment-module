"""Lead endpoints (contract C2). Check order: sign-in 401, role 403, lead 404, then input 422."""

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Role
from accounts.permissions import require_owner, require_role, require_signed_in
from accounts.serializers import ErrorResponseSerializer
from crm.api_errors import NotFound, ValidationFailed
from crm.paging import paginate
from leads import queries, services
from leads.rules import search_error
from leads.serializers import (
    LeadInSerializer,
    LeadPageSerializer,
    LeadSerializer,
    ReassignInSerializer,
    SalespersonSerializer,
)

LEAD_ID = OpenApiParameter("lead_id", int, OpenApiParameter.PATH)
PAGE = OpenApiParameter("page", int, OpenApiParameter.QUERY, description="Starts at 1.")
SEARCH = OpenApiParameter(
    "q",
    str,
    OpenApiParameter.QUERY,
    description=(
        "Matches lead names and follow-up notes, case-insensitively, in English or Bangla. "
        "At most 200 characters."
    ),
)


def _search_text(raw: str | None) -> str | None:
    """A blank search is no search; a text over the limit is a 422 naming q."""
    text = (raw or "").strip()
    message = search_error(text)
    if message:
        raise ValidationFailed(fields={"q": message})
    return text or None


def _error(description):
    return OpenApiResponse(ErrorResponseSerializer, description=description)


def _lead_id(raw: str) -> int:
    """A lead id that is not a whole number is a lead that does not exist."""
    if not raw.isdecimal():
        raise NotFound()
    return int(raw)


class LeadListView(APIView):
    @extend_schema(
        operation_id="leads_list",
        parameters=[PAGE, SEARCH],
        responses={
            200: LeadPageSerializer,
            401: _error("Not signed in."),
            422: _error("Bad page or search value; the error names the field."),
        },
    )
    def get(self, request):
        user = require_signed_in(request.user)
        search = _search_text(request.query_params.get("q"))
        page = paginate(queries.visible_leads(user, search), request.query_params.get("page"))
        page["results"] = LeadSerializer(page["results"], many=True).data
        return Response(page)

    @extend_schema(
        request=LeadInSerializer,
        responses={
            201: LeadSerializer,
            401: _error("Not signed in."),
            403: _error("Not a manager; no lead is created."),
            422: _error("Missing or bad field; the error names each one."),
        },
    )
    def post(self, request):
        manager = require_role(request.user, Role.MANAGER)
        data = request.data if isinstance(request.data, dict) else {}
        lead = services.create_lead(manager, data.get("name"), data.get("assignee"))
        return Response(LeadSerializer(lead).data, status=status.HTTP_201_CREATED)


class LeadDetailView(APIView):
    @extend_schema(
        operation_id="leads_detail",
        parameters=[LEAD_ID],
        responses={
            200: LeadSerializer,
            401: _error("Not signed in."),
            404: _error("No such lead, or not owned by this salesperson."),
        },
    )
    def get(self, request, lead_id):
        user = require_signed_in(request.user)
        lead = queries.find_lead(_lead_id(lead_id))
        if lead is None:
            raise NotFound()
        require_owner(user, lead)
        return Response(LeadSerializer(lead).data)


class LeadReassignView(APIView):
    @extend_schema(
        parameters=[LEAD_ID],
        request=ReassignInSerializer,
        responses={
            200: LeadSerializer,
            401: _error("Not signed in."),
            403: _error("Not a manager."),
            404: _error("No such lead."),
            422: _error("The new owner is the current owner, a manager or not valid."),
        },
    )
    def post(self, request, lead_id):
        manager = require_role(request.user, Role.MANAGER)
        lead_id = _lead_id(lead_id)
        data = request.data if isinstance(request.data, dict) else {}
        lead = services.reassign_lead(manager, lead_id, data.get("assignee"))
        return Response(LeadSerializer(lead).data)


class SalespeopleView(APIView):
    @extend_schema(
        responses={
            200: SalespersonSerializer(many=True),
            401: _error("Not signed in."),
            403: _error("Not a manager."),
        },
    )
    def get(self, request):
        require_role(request.user, Role.MANAGER)
        return Response(SalespersonSerializer(queries.salespeople(), many=True).data)
