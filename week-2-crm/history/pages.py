"""History screen for one lead (US5.3). The page only shows entries; the API decides access."""

from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from accounts.models import Role
from accounts.services import current_user
from crm.api_errors import ApiError
from history.services import history_page
from leads import queries


@require_GET
def history_page_view(request, lead_id):
    user = current_user(request)
    if user is None:
        return redirect("login")
    lead = queries.find_lead(lead_id)
    if lead is None or (user.role != Role.MANAGER and lead.owner_id != user.pk):
        raise Http404("Not found.")
    try:
        page = history_page(lead, request.GET.get("page"))
    except ApiError:
        page = history_page(lead, None)
    context = {
        "user": user,
        "lead": lead,
        "history": page,
        "previous_page": page["page"] - 1 if page["page"] > 1 else None,
        "next_page": page["page"] + 1 if page["page"] * page["page_size"] < page["count"] else None,
    }
    return render(request, "history/history.html", context)
