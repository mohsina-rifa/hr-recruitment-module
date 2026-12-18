"""Pure interview rules: no database, no clock. The messages are the ones shown.

The list order is written here as query expressions; building them reads nothing, so the
order is defined in one place for both lists (BR6.1, BR6.2).
"""

import unicodedata
from datetime import datetime

from django.db.models import Case, F, IntegerField, Q, Value, When

from core.time import WEEKEND, to_dhaka, touches_weekend
from interviews.models import NOTE_MAX, REASON_MAX, SCHEDULED

INTERVIEWER_MESSAGE = "Choose an interviewer."
ENDS_MESSAGE = "The end must be after the start."
WEEKEND_MESSAGE = "Interviews cannot be on a Friday or Saturday (Dhaka time)."
NOTE_REQUIRED_MESSAGE = "Write a note about the interview."
NOTE_TOO_LONG_MESSAGE = f"Write a note of at most {NOTE_MAX:,} characters."
REASON_TOO_LONG_MESSAGE = f"Enter a reason of at most {REASON_MAX} characters."
NOTHING_TO_CHANGE_MESSAGE = "Send the interviewer, the start or the end to change."
WRONG_STEP_MESSAGE = "Interviews can be scheduled only for an applicant at the Interview step."
NOT_SCHEDULED_MESSAGE = "Only a Scheduled interview can be changed."
TOO_EARLY_MESSAGE = "An interview can be completed only once it has ended."


def weekend_field(start: datetime, end: datetime) -> str | None:
    """The field to name when [start, end) touches a Dhaka Friday or Saturday, else None.

    A start on the weekend names starts_at; a weekday start that runs into the weekend names
    ends_at. Needs end > start, so it runs after that check (BR1.4 before BR1.5).
    """
    if to_dhaka(start).weekday() in WEEKEND:
        return "starts_at"
    if touches_weekend(start, end):
        return "ends_at"
    return None


def clean_text(value: str | None) -> str:
    """A note or reason as stored: NFC and trimmed, so it is counted and kept as typed."""
    return unicodedata.normalize("NFC", value or "").strip()


_OPEN = Q(status=SCHEDULED)

# Scheduled first by start, soonest first; then Completed and Cancelled by start, newest
# first; id breaks ties.
ORDER_KEYS = {
    "is_open": Case(When(_OPEN, then=Value(0)), default=Value(1), output_field=IntegerField()),
    "open_start": Case(When(_OPEN, then=F("starts_at"))),
    "closed_start": Case(When(~_OPEN, then=F("starts_at"))),
}
ORDER_BY = (
    "is_open",
    F("open_start").asc(nulls_last=True),
    F("closed_start").desc(nulls_last=True),
    "id",
)
