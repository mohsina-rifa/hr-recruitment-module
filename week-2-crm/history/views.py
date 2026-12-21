"""History endpoints (contract C8; BR5.7, BR5.10).

Check order for the list: sign-in 401, then 404 for a lead the caller may not see (another
salesperson's lead, or a lead that does not exist), then the page check (422), then the query.
Entries have no edit or delete route: PUT, PATCH and DELETE fall through to 405 (BR5.10).
"""

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import require_owner, require_signed_in
from accounts.serializers import ErrorResponseSerializer
from crm.api_errors import NotFound
from history.serializers import HistoryPageSerializer
from history.services import history_page
from leads import queries

LEAD_ID = OpenApiParameter("lead_id", int, OpenApiParameter.PATH)
PAGE = OpenApiParameter("page", int, OpenApiParameter.QUERY, description="Starts at 1.")


def _error(description):
    return OpenApiResponse(ErrorResponseSerializer, description=description)


def _numeric_id(raw: str) -> int:
    """An id that is not a whole number is a record that does not exist."""
    if not raw.isdecimal():
        raise NotFound()
    return int(raw)


class LeadHistoryView(APIView):
    @extend_schema(
        operation_id="lead_history_list",
        parameters=[LEAD_ID, PAGE],
        responses={
            200: HistoryPageSerializer,
            401: _error("Not signed in."),
            404: _error("No such lead, or not visible to this user (another salesperson's)."),
            422: _error("Bad page value; the error names page."),
        },
    )
    def get(self, request, lead_id):
        user = require_signed_in(request.user)
        lead = queries.find_lead(_numeric_id(lead_id))
        if lead is None:
            raise NotFound()
        require_owner(user, lead)
        return Response(history_page(lead, request.query_params.get("page")))


class HistoryEntryView(APIView):
    """Declares no handler: every method on an entry answers 405 (BR5.10; AC5.4.1, AC5.4.2)."""
