"""Pages owned by Offers (u6 W7): the recruiter's Offers page and the printable offer letter.

The Offers page arrives complete with its first page, so the list and the pager work as links
with JavaScript off; offers-page.js adds fetching. The letter is rendered whole on the server
from the offer's own frozen clauses, with no loading step, and prints without the site's
header and buttons (BR9.3). Text is NFC-normalised so Bangla shows as one form (NFR4.6).
"""

import unicodedata

from django.http import Http404
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.exceptions import ValidationError

from applications.selectors import job_choices
from core import time as clock
from core.auth import RECRUITER, staff_page_required
from core.errors import NotFound
from core.pagination import page_links, paginate_or_first
from offers import rules, selectors
from offers.models import Offer
from offers.serializers import OfferSerializer, parse_offer_query

FILTER_ERROR = "Some filters are not valid. Clear the filters to see every offer."
EMPTY_PANEL = {"rows": [], "paging": {}}
STATUS_LABELS = dict(Offer.Status.choices)


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def salary_text(salary: int) -> str:
    return f"{salary:,} BDT"


def expiry_text(expires_on) -> str:
    """e.g. "28 June 2026 (Dhaka time)": an offer can be accepted until the end of that day."""
    if expires_on is None:
        return "No expiry date yet"
    return f"{expires_on.day} {expires_on:%B %Y} (Dhaka time)"


def _shown(offer: Offer, now) -> Offer:
    """What a plain row or the letter shows, worked out once."""
    offer.status_label = STATUS_LABELS[rules.status_on_read(offer, now)]
    offer.salary_text = salary_text(offer.salary)
    offer.expiry_text = expiry_text(offer.expires_on)
    offer.applicant_name = _nfc(offer.application.full_name)
    return offer


@ensure_csrf_cookie
@staff_page_required(RECRUITER)
def recruiter_offers_page(request):
    now = clock.now_utc()
    context = {
        "values": request.GET,
        "status_choices": Offer.Status.choices,
        "job_choices": job_choices(),
    }
    try:
        query = parse_offer_query(request.GET)
        rows = selectors.for_job(query.get("job"), query.get("status"), now)
        page = paginate_or_first(rows, request.GET)
    except ValidationError:
        context.update(filter_error=FILTER_ERROR, rows=[], panel_data=EMPTY_PANEL)
        return render(request, "recruiter/offers.html", context, status=422)
    rows = [_shown(offer, now) for offer in page["results"]]
    context.update(
        page=page,
        rows=rows,
        # The script starts from exactly what the server showed (filters come from the link).
        panel_data={
            "rows": OfferSerializer(rows, many=True, context={"now": now}).data,
            "paging": {key: page[key] for key in ("count", "page", "page_size")},
        },
        **page_links(page, request.GET),
    )
    return render(request, "recruiter/offers.html", context)


@staff_page_required(RECRUITER)
def offer_letter_page(request, offer_id: int):
    try:
        offer = selectors.get_offer(offer_id)
    except NotFound:
        raise Http404 from None
    _shown(offer, clock.now_utc())
    clauses = [
        {"title": _nfc(clause.title), "body": _nfc(clause.body)} for clause in offer.clauses.all()
    ]
    context = {
        "offer": offer,
        "clauses": clauses,
        "job_title": _nfc(offer.application.job.title),
        "type_label": offer.get_employment_type_display(),
    }
    return render(request, "offers/letter.html", context)
