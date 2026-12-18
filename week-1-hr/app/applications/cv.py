"""The CV check and the private CV folder.

A CV is judged by its content only: the name and content type the browser sends are
never trusted (BR4.2, NFR5.14). Accepted files are kept outside the web root under a
generated name, so no public URL can reach them (BR4.3, NFR5.15).
"""

import logging
import re
import unicodedata
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path

import docx
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from pypdf import PdfReader

from applications.rules import CV_EMPTY_MESSAGE, CV_SIZE_MESSAGE, CV_TYPE_MESSAGE
from core.errors import Invalid

logger = logging.getLogger("applications.cv")

CV_MAX_BYTES = 5 * 1024 * 1024
# A DOCX is a zip archive; these bound what python-docx may expand (NFR5.19).
ZIP_MAX_EXPANDED_BYTES = 50 * 1024 * 1024
ZIP_MAX_MEMBERS = 1000
ORIGINAL_NAME_MAX = 150
PDF = "pdf"
DOCX = "docx"
# Bidirectional controls (for example a right-to-left override before "fdp.exe") can make
# a name display as something it is not; they go with the other control characters.
BIDI_CONTROLS = frozenset(map(chr, [*range(0x202A, 0x202F), *range(0x2066, 0x206A)]))


@dataclass(frozen=True)
class CheckedCv:
    file: object
    kind: str


def _is_pdf(file) -> bool:
    file.seek(0)
    try:
        reader = PdfReader(file)
        if reader.is_encrypted and not reader.decrypt(""):
            return False
        return len(reader.pages) > 0
    except Exception:
        # Any reader failure means "not a readable PDF": the person gets 422 cv, never a 500.
        return False


def zip_within_limits(file) -> bool:
    """False when the archive would expand past 50 MB or has more than 1,000 members."""
    file.seek(0)
    with zipfile.ZipFile(file) as archive:
        members = archive.infolist()
    expanded = sum(member.file_size for member in members)
    return len(members) <= ZIP_MAX_MEMBERS and expanded <= ZIP_MAX_EXPANDED_BYTES


def _is_docx(file) -> bool:
    try:
        if not zip_within_limits(file):
            return False
        file.seek(0)
        docx.Document(file)
    except Exception:
        # Not a zip, not a Word document, or a reader error: 422 cv, never a 500.
        return False
    return True


def detect_cv_type(file) -> str:
    """Return "pdf" or "docx" from the file's content, or raise Invalid naming cv (BR4.1, BR4.2).

    `file` is an uploaded file: it has a `size` and can be read and rewound.
    """
    if file.size == 0:
        raise Invalid("cv", CV_EMPTY_MESSAGE)
    if file.size > CV_MAX_BYTES:
        raise Invalid("cv", CV_SIZE_MESSAGE)
    if _is_pdf(file):
        kind = PDF
    elif _is_docx(file):
        kind = DOCX
    else:
        raise Invalid("cv", CV_TYPE_MESSAGE)
    file.seek(0)
    return kind


def clean_filename(name: str | None, kind: str) -> str:
    """The uploaded name as a label only: last path part, no control characters, 150 at most."""
    last_part = re.split(r"[\\/]", unicodedata.normalize("NFC", name or ""))[-1]
    kept = "".join(
        char
        for char in last_part
        if unicodedata.category(char) != "Cc" and char not in BIDI_CONTROLS
    )
    return kept.strip()[:ORIGINAL_NAME_MAX].strip() or f"cv.{kind}"


def cv_storage() -> FileSystemStorage:
    """The private CV folder, read from the setting on each call so tests can move it.

    Files are readable by the app's own user only. The storage's URL is never used:
    no view or route serves this folder.
    """
    return FileSystemStorage(
        location=Path(settings.PRIVATE_MEDIA_ROOT) / "cvs",
        file_permissions_mode=0o600,
        directory_permissions_mode=0o700,
    )


def store_cv(checked: CheckedCv) -> str:
    """Save the CV under a new random name and return that name."""
    checked.file.seek(0)
    return cv_storage().save(f"{uuid.uuid4().hex}.{checked.kind}", checked.file)


def delete_cv(name: str) -> None:
    """Remove a stored CV; a missing file is fine, and a failure is logged, never raised.

    Called while another error is on its way out, which must not be hidden by this one.
    """
    try:
        cv_storage().delete(name)
    except OSError as exc:
        logger.warning("application.cv_delete_failed", extra={"error_type": type(exc).__name__})
