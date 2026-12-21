"""Team endpoint (contract C2; BR5.1, BR5.2). Check order: sign-in 401, role 403, page 422."""

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Role
from accounts.permissions import require_role
from accounts.serializers import ErrorResponseSerializer
from team.serializers import TeamPageSerializer
from team.services import team_page

PAGE = OpenApiParameter("page", int, OpenApiParameter.QUERY, description="Starts at 1.")


class TeamView(APIView):
    @extend_schema(
        operation_id="team_get",
        parameters=[PAGE],
        responses={
            200: TeamPageSerializer,
            401: OpenApiResponse(ErrorResponseSerializer, description="Not signed in."),
            403: OpenApiResponse(ErrorResponseSerializer, description="Not a manager."),
            422: OpenApiResponse(
                ErrorResponseSerializer, description="Bad page value; the error names page."
            ),
        },
    )
    def get(self, request):
        require_role(request.user, Role.MANAGER)
        return Response(team_page(request.query_params.get("page")))
