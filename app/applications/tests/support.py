"""Shared test helpers for applying: the committed CV files and one apply request."""

import re
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile

FIXTURES = Path(__file__).parent / "fixtures"
FIVE_MIB = 5 * 1024 * 1024
NUSRAT = "nusrat@example.com"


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
