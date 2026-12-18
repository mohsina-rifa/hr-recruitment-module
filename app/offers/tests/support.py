"""Shared helpers for the offer tests: jobs with openings and hires, applicants brought to Offer
the real way (a Completed interview, then a pipeline move), offers stored directly for set-up,
and one request per offer endpoint. Staff clients come from U4's `staff_csrf_client`, so every
write must carry a CSRF token. The request body, CSRF and audit helpers are the interview
tests' own, shared rather than copied."""

import itertools
from datetime import UTC, date, datetime, timedelta

from applications.tests.support import make_application
from core.tests.support import FROZEN_NOW
from interviews.tests.support import _OMITTED, _headers, _sent, make_interview
from interviews.tests.support import audit_entries as audit_entries
from jobs.tests.factories import make_published_job

_slots = itertools.count(1)

# The stories' "today" is Sunday 14 June 2026 in Dhaka. An offer expiring on 14 June stops at
# 00:00 Dhaka on 15 June, which is 18:00 UTC on 14 June.
TODAY = date(2026, 6, 14)
YESTERDAY = date(2026, 6, 13)
LATER = date(2026, 6, 28)
LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)
CUTOFF = datetime(2026, 6, 14, 18, 0, tzinfo=UTC)
SALARY_MIN = 40000
SALARY_MAX = 60000


def job_with(openings, hired=0, **fields):
    """A published, open job with `openings` and `hired` applicants already at step Hired."""
    values = {
        "title": "Backend Developer",
        "salary_min": SALARY_MIN,
        "salary_max": SALARY_MAX,
        "employment_type": "permanent",
        "deadline": "2026-12-31",
        **fields,
    }
    job = make_published_job(FROZEN_NOW, openings=openings, **values)
    for _ in range(hired):
        make_application(job, "hired")
    return job


def at_offer(job, recruiter, interviewer, **fields):
    """An applicant moved to Offer through the real pipeline gate: a Completed interview first.

    Each applicant gets its own past hour, so the interviewer's Completed interviews never clash.
    """
    from applications.services import PipelineService

    application = make_application(job, "interview", **fields)
    starts_at = FROZEN_NOW - timedelta(hours=2 * next(_slots))
    make_interview(
        application, interviewer, starts_at, starts_at + timedelta(hours=1), status="completed"
    )
    return PipelineService.move(application.id, recruiter, FROZEN_NOW, "offer", "", 1)


def make_offer(application, actor, status="draft", **fields):
    """Store an offer directly in any status: test set-up only, the service makes them."""
    from offers.models import Offer

    sent = status in ("sent", "accepted", "declined", "expired")
    values = {
        "salary": SALARY_MIN,
        "employment_type": application.job.employment_type,
        "snapshot_differs": False,
        "expires_on": LATER if sent else None,
        "sent_at": FROZEN_NOW if sent else None,
        "created_at": FROZEN_NOW,
        **fields,
    }
    return Offer.objects.create(application=application, created_by=actor, status=status, **values)


def _text(value):
    return value.isoformat() if isinstance(value, date) else value


def _post(client, url, body, csrf):
    return client.post(url, body, format="json", **_headers(client, csrf))


def create_api(client, application_id, salary=_OMITTED, expires_on=_OMITTED, *, csrf=True):
    body = _sent(salary=salary, expires_on=_text(expires_on))
    return _post(client, f"/api/v1/applications/{application_id}/offers", body, csrf)


def patch_api(client, offer_id, body, *, csrf=True):
    url = f"/api/v1/offers/{offer_id}"
    return client.patch(url, body, format="json", **_headers(client, csrf))


def send_api(client, offer_id, *, csrf=True):
    return _post(client, f"/api/v1/offers/{offer_id}/send", {}, csrf)


def respond_api(client, offer_id, response=_OMITTED, *, csrf=True):
    return _post(client, f"/api/v1/offers/{offer_id}/response", _sent(response=response), csrf)


def withdraw_api(client, offer_id, reason=_OMITTED, *, csrf=True):
    return _post(client, f"/api/v1/offers/{offer_id}/withdraw", _sent(reason=reason), csrf)


def read_api(client, offer_id):
    return client.get(f"/api/v1/offers/{offer_id}")


def application_offers_api(client, application_id, **params):
    return client.get(f"/api/v1/applications/{application_id}/offers", params)


def job_offers_api(client, **params):
    return client.get("/api/v1/offers", params)


def letter_page(client, offer_id):
    return client.get(f"/offers/{offer_id}/letter")


def reloaded(offer):
    offer.refresh_from_db()
    return offer


def counts_for(job, now=FROZEN_NOW) -> tuple[int, int]:
    """The job's hired and reserved counts as the services read them."""
    from jobs.services import committed_openings

    return committed_openings(job.id, now)
