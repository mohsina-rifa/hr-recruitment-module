"""Pure apply and pipeline rules: no database, no clock. The messages are the ones shown."""

import unicodedata
from typing import NamedTuple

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


# The pipeline (BR1.1-BR1.3).

APPLIED = "applied"
SCREENING = "screening"
INTERVIEW = "interview"
OFFER = "offer"
HIRED = "hired"
REJECTED = "rejected"
WITHDRAWN = "withdrawn"
STEPS = (APPLIED, SCREENING, INTERVIEW, OFFER, HIRED, REJECTED, WITHDRAWN)
MAIN_PATH = (APPLIED, SCREENING, INTERVIEW, OFFER, HIRED)
ACTIVE_STEPS = (APPLIED, SCREENING, INTERVIEW, OFFER)

FORWARD = "forward"
BACK = "back"
REJECT = "reject"
WITHDRAW = "withdraw"
UNDO_REJECT = "undo_reject"
REASON_REQUIRED_KINDS = frozenset({BACK, WITHDRAW, UNDO_REJECT})

REASON_MAX = 500
REASON_REQUIRED_MESSAGE = "Enter a reason for this move."
REASON_TOO_LONG_MESSAGE = f"Enter a reason of at most {REASON_MAX} characters."


class Move(NamedTuple):
    kind: str
    reason_required: bool


def _move(kind: str) -> Move:
    return Move(kind, kind in REASON_REQUIRED_KINDS)


def allowed_moves(step: str, rejected_from: str) -> dict[str, Move]:
    """The moves allowed from `step`, keyed by target step, in the order the screen offers them.

    Forward one step, back one step, reject or withdraw from any active step; a rejection
    goes back only to the step it came from; Hired and Withdrawn are final (BR1.1).
    """
    if step == REJECTED:
        return {rejected_from: _move(UNDO_REJECT)} if rejected_from in ACTIVE_STEPS else {}
    if step not in ACTIVE_STEPS:
        return {}
    position = MAIN_PATH.index(step)
    moves = {MAIN_PATH[position + 1]: _move(FORWARD)}
    if position > 0:
        moves[MAIN_PATH[position - 1]] = _move(BACK)
    moves[REJECTED] = _move(REJECT)
    moves[WITHDRAWN] = _move(WITHDRAW)
    return moves


def allowed_moves_list(step: str, rejected_from: str) -> list[dict]:
    """allowed_moves as the API writes it: [{to_step, kind, reason_required}, ...]."""
    return [
        {"to_step": target, "kind": move.kind, "reason_required": move.reason_required}
        for target, move in allowed_moves(step, rejected_from).items()
    ]


def clean_reason(value: str | None) -> str:
    """The reason to store: NFC and trimmed, so it is counted and kept as typed (BR1.3)."""
    return unicodedata.normalize("NFC", value or "").strip()
