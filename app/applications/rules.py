"""Pure apply rules: no database, no clock. The messages are the ones the form shows."""

import unicodedata

from accounts.models import normalise_staff_email

FULL_NAME_MAX = 150
EMAIL_MAX = 254

NAME_MESSAGE = "Enter your full name (up to 150 characters)."
EMAIL_MESSAGE = "Enter a valid email address."
CV_TYPE_MESSAGE = "Please choose a PDF or DOCX file."
CV_SIZE_MESSAGE = "Your CV must be 5 MB or smaller."
CV_EMPTY_MESSAGE = "Your CV file is empty."
DUPLICATE_MESSAGE = "You have already applied for this job."
CLOSED_MESSAGE = "This job is no longer taking applications."


def normalise_email(email: str) -> str:
    """The once-per-job key: NFC, trimmed, lower case (BR3.1).

    Staff emails follow the same rule (Q2 A), so both use the one implementation.
    """
    return normalise_staff_email(email)


def valid_email(email: str) -> bool:
    """Trimmed, at most 254 characters, exactly one @ with text on both sides (BR2.2)."""
    email = email.strip()
    if not email or len(email) > EMAIL_MAX or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and bool(domain)


def clean_full_name(value: str) -> str | None:
    """The name to store (NFC, trimmed), or None when it is empty or over 150 characters.

    NFC first, so a Bangla name typed with decomposed characters is counted and stored
    the same as its composed form (BR2.1, NFR4).
    """
    name = unicodedata.normalize("NFC", value).strip()
    if not name or len(name) > FULL_NAME_MAX:
        return None
    return name
