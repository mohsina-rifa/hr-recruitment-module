"""Shared helpers for the interview tests: Dhaka times, interviews stored directly for set-up,
and one request per interview endpoint. Staff clients come from U4's `staff_csrf_client`, so
every write must carry a CSRF token."""

from datetime import UTC, datetime

from core.time import DHAKA

_OMITTED = object()
SECOND_INTERVIEWER_EMAIL = "rakib.test@acme.example"
# Thursday 18 June 2026, 12:00 in Dhaka, when the seed tests run the seed: the next working
# day is Sunday 21 June and the previous one is Wednesday 17 June.
THURSDAY_NOON = datetime(2026, 6, 18, 6, 0, tzinfo=UTC)


def dhaka(year, month, day, hour=0, minute=0) -> datetime:
    """An aware instant given as Dhaka wall time (UTC+6, no daylight saving)."""
    return datetime(year, month, day, hour, minute, tzinfo=DHAKA)


# Monday 15 June 2026 in Dhaka, the day the stories book; the frozen "today" is Sunday 14 June.
TEN = dhaka(2026, 6, 15, 10)
TEN_30 = dhaka(2026, 6, 15, 10, 30)
ELEVEN = dhaka(2026, 6, 15, 11)
ELEVEN_30 = dhaka(2026, 6, 15, 11, 30)
TWELVE = dhaka(2026, 6, 15, 12)


def utc_text(instant: datetime) -> str:
    """The instant as the API writes it: ISO 8601 in UTC with a Z."""
    return instant.astimezone(UTC).isoformat().replace("+00:00", "Z")


def make_interview(application, interviewer, starts_at, ends_at, status="scheduled", **fields):
    """Store an interview directly in any status: test set-up only, the service books them."""
    from interviews.models import Interview

    return Interview.objects.create(
        application=application,
        interviewer=interviewer,
        applicant_key=application.email_key,
        starts_at=starts_at,
        ends_at=ends_at,
        status=status,
        created_at=starts_at,
        **fields,
    )


def _headers(client, csrf: bool) -> dict:
    return {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value} if csrf else {}


def _sent(**values) -> dict:
    """The body with every value left as _OMITTED dropped, so that field is not sent at all."""
    return {name: value for name, value in values.items() if value is not _OMITTED}


def _text(value):
    return value.isoformat() if isinstance(value, datetime) else value


def schedule_api(
    client,
    application=_OMITTED,
    interviewer=_OMITTED,
    starts_at=_OMITTED,
    ends_at=_OMITTED,
    *,
    csrf=True,
):
    body = _sent(
        application=application,
        interviewer=interviewer,
        starts_at=_text(starts_at),
        ends_at=_text(ends_at),
    )
    return client.post("/api/v1/interviews", body, format="json", **_headers(client, csrf))


def reschedule_api(
    client, interview_id, interviewer=_OMITTED, starts_at=_OMITTED, ends_at=_OMITTED, *, csrf=True
):
    body = _sent(interviewer=interviewer, starts_at=_text(starts_at), ends_at=_text(ends_at))
    return client.patch(
        f"/api/v1/interviews/{interview_id}", body, format="json", **_headers(client, csrf)
    )


def cancel_api(client, interview_id, reason=_OMITTED, *, csrf=True):
    return client.post(
        f"/api/v1/interviews/{interview_id}/cancel",
        _sent(reason=reason),
        format="json",
        **_headers(client, csrf),
    )


def complete_api(client, interview_id, note=_OMITTED, *, csrf=True):
    return client.post(
        f"/api/v1/my/interviews/{interview_id}/complete",
        _sent(note=note),
        format="json",
        **_headers(client, csrf),
    )


def reloaded(interview):
    interview.refresh_from_db()
    return interview


def audit_entries(action: str) -> list:
    from audit.models import AuditEntry

    return list(AuditEntry.objects.filter(action=action).order_by("id"))
