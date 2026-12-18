"""Shared test helpers: the committed CV files, one apply request, applicants at any step,
staff clients that must send a CSRF token, and one move request."""

import itertools
import re
import uuid
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from core.tests.support import FROZEN_NOW, assert_error

FIXTURES = Path(__file__).parent / "fixtures"
FIVE_MIB = 5 * 1024 * 1024
NUSRAT = "nusrat@example.com"
STEPS = ("applied", "screening", "interview", "offer", "hired", "rejected", "withdrawn")
ACTIVE_STEPS = ("applied", "screening", "interview", "offer")
BANGLA_REASON = "প্রার্থী ভুল ধাপে ছিলেন, তাই আগের ধাপে ফেরানো হলো।"
_OMITTED = object()
_numbers = itertools.count(1)


def make_application(job, step="applied", *, rejected_from="", created_at=FROZEN_NOW, **fields):
    """Store an application directly at any step: test set-up only, the app moves it."""
    from applications.models import Application

    number = next(_numbers)
    email = fields.pop("email", f"applicant{number}@example.com")
    values = {
        "full_name": f"Applicant {number}",
        "cv_file": f"{uuid.uuid4().hex}.pdf",
        "cv_original_name": "cv.pdf",
        "cv_type": "pdf",
        "cv_size": 1,
        **fields,
    }
    return Application.objects.create(
        job=job,
        email=email,
        email_key=email.lower(),
        snapshot_salary_min=job.salary_min,
        snapshot_salary_max=job.salary_max,
        snapshot_employment_type=job.employment_type,
        step=step,
        rejected_from=rejected_from,
        created_at=created_at,
        **values,
    )


def staff_csrf_client(user) -> APIClient:
    """A signed-in client that is refused without a CSRF token, holding the cookie."""
    client = APIClient(enforce_csrf_checks=True)
    client.get("/login")
    client.force_login(user)
    return client


def move_api(
    client, application_id, to_step=_OMITTED, reason=_OMITTED, version=_OMITTED, *, csrf=True
):
    """POST one move; a field left as _OMITTED is not sent at all."""
    sent = {"to_step": to_step, "reason": reason, "version": version}
    body = {name: value for name, value in sent.items() if value is not _OMITTED}
    headers = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value} if csrf else {}
    return client.post(
        f"/api/v1/applications/{application_id}/moves", body, format="json", **headers
    )


def assert_refused(response, current_step) -> list[str]:
    """Assert a 409 conflict carrying the current step; return the allowed target steps."""
    body = assert_error(response, 409, "conflict")
    assert body["current_step"] == current_step, body
    return [move["to_step"] for move in body["allowed_moves"]]


def assert_moved(response, step, version) -> dict:
    assert response.status_code == 200, response.content
    body = response.json()
    assert (body["step"], body["version"]) == (step, version)
    return body


def assert_cannot_apply_again_after(recruiter_client, anonymous_client, job, to_step, reason):
    """Apply through U3's API, make one real move, then apply again: 409, one application."""
    from applications.models import Application

    assert apply_api(anonymous_client, job.id).status_code == 201
    application = Application.objects.get(job=job)
    assert_moved(move_api(recruiter_client, application.id, to_step, reason, 1), to_step, 2)

    assert_error(apply_api(anonymous_client, job.id), 409, "duplicate_application")
    assert Application.objects.filter(job=job).count() == 1


def history_api(client, application_id, **params):
    return client.get(f"/api/v1/applications/{application_id}/history", params)


def reloaded(application):
    application.refresh_from_db()
    return application


def event_count(application) -> int:
    from applications.models import PipelineEvent

    return PipelineEvent.objects.filter(application_id=application.pk).count()


def fixture_bytes(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def upload(name: str = "cv.pdf", content: bytes | None = None) -> SimpleUploadedFile:
    """A CV as the browser would send it; the content defaults to the real PDF."""
    return SimpleUploadedFile(name, fixture_bytes("real.pdf") if content is None else content)


def padded_pdf(size: int) -> bytes:
    """real.pdf grown to exactly `size` bytes by a trailing comment.

    A second startxref/%%EOF pair after the comment points at the original cross-reference
    table, so the result is still a valid PDF that pypdf opens with its one page.
    """
    real = fixture_bytes("real.pdf")
    offset = int(re.findall(rb"startxref\s+(\d+)", real)[-1])
    tail = b"\nstartxref\n%d\n%%%%EOF\n" % offset
    padding = size - len(real) - 1 - len(tail)
    return real + b"%" + b"x" * padding + tail


def stored_cvs(folder: Path) -> list[str]:
    return sorted(path.name for path in folder.iterdir()) if folder.exists() else []


def apply_api(
    client, job_id, *, full_name="Nusrat Jahan", email=NUSRAT, cv=None, csrf=True, **extra
):
    """POST the multipart apply request; `cv=False` leaves the file out."""
    data = {"full_name": full_name, "email": email, **extra}
    if cv is not False:
        data["cv"] = cv if cv is not None else upload()
    headers = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value} if csrf else {}
    return client.post(
        f"/api/v1/public/jobs/{job_id}/applications", data, format="multipart", **headers
    )
