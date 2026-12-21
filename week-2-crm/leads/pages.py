"""Lead screens: list by role, create form (manager only), detail with reassign (BR2.2).

The pages only show data. The API still makes every access decision.
"""

from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from accounts.models import Role
from accounts.services import current_user
from crm.api_errors import ApiError
from crm.paging import PAGE_SIZE, paginate
from domain_shared.time_core import normalize_minute
from followups.pages import follow_up_rows
from leads import queries
from leads.rules import search_error


def dhaka_text(moment) -> str:
    return normalize_minute(moment).strftime("%d %b %Y, %H:%M")


@require_GET
def lead_list_page(request):
    user = current_user(request)
    if user is None:
        return redirect("login")
    search = (request.GET.get("q") or "").strip()
    if search_error(search):
        search = ""
    try:
        page = paginate(queries.visible_leads(user, search or None), request.GET.get("page"))
    except ApiError:
        page = paginate(queries.visible_leads(user, search or None), None)
    has_next = page["page"] * PAGE_SIZE < page["count"]
    context = {
        "user": user,
        "leads": page["results"],
        "search": search,
        "page": page["page"],
        "previous_page": page["page"] - 1 if page["page"] > 1 else None,
        "next_page": page["page"] + 1 if has_next else None,
    }
    return render(request, "leads/list.html", context)


@require_GET
def lead_create_page(request):
    user = current_user(request)
    if user is None:
        return redirect("login")
    if user.role != Role.MANAGER:
        return redirect("lead-list")
    return render(
        request, "leads/create.html", {"user": user, "salespeople": queries.salespeople()}
    )


@require_GET
def lead_detail_page(request, lead_id):
    user = current_user(request)
    if user is None:
        return redirect("login")
    lead = queries.find_lead(lead_id)
    if lead is None or (user.role != Role.MANAGER and lead.owner_id != user.pk):
        raise Http404("Not found.")
    context = {
        "user": user,
        "lead": lead,
        "created_text": dhaka_text(lead.created_at),
        "salespeople": queries.salespeople() if user.role == Role.MANAGER else [],
        "follow_ups": follow_up_rows(lead),
        "is_owner": user.role == Role.SALESPERSON and lead.owner_id == user.pk,
    }
    return render(request, "leads/detail.html", context)
