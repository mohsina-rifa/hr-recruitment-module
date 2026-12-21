"""Team page for the manager (US5.1). A salesperson gets 403; the API makes the access decision."""

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from accounts.models import Role
from accounts.services import current_user
from crm.api_errors import ApiError
from team.services import team_page


@require_GET
def team_page_view(request):
    user = current_user(request)
    if user is None:
        return redirect("login")
    if user.role != Role.MANAGER:
        raise PermissionDenied()
    try:
        page = team_page(request.GET.get("page"))
    except ApiError:
        page = team_page(None)
    context = {
        "user": user,
        "team": page,
        "previous_page": page["page"] - 1 if page["page"] > 1 else None,
        "next_page": page["page"] + 1 if len(page["results"]) == page["page_size"] else None,
    }
    return render(request, "team/team.html", context)
