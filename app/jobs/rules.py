"""Pure job rules: no database, no clock. `now` is always passed in."""

from datetime import date, datetime

from core.errors import Conflict, Invalid
from core.time import dhaka_date

DRAFT = "draft"
PUBLISHED = "published"


def check_publish(status: str, deadline: date, now: datetime) -> None:
    """Only a Draft whose deadline is today or later in Dhaka can be published (BR5.1, BR5.3)."""
    if status != DRAFT:
        raise Conflict("Only a draft job can be published.")
    if deadline < dhaka_date(now):
        raise Invalid("deadline", "The deadline has passed. Choose today or a later date.")


def check_deadline_edit(status: str, new_deadline: date, now: datetime) -> None:
    """A Published job's deadline cannot move into the past (BR5.2)."""
    if status == PUBLISHED and new_deadline < dhaka_date(now):
        raise Invalid("deadline", "A published job's deadline cannot be in the past.")


def check_openings(new_openings: int, hired: int, reserved: int) -> None:
    """Openings never fall below hired plus reserved (BR4.7)."""
    if new_openings < hired + reserved:
        raise Invalid(
            "openings", f"Openings cannot be lower than {hired + reserved} (hired plus reserved)."
        )
