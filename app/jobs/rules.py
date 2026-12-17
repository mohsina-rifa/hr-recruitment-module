"""Pure job rules: no database, no clock. `now` is always passed in."""

from datetime import date, datetime

from core.errors import Conflict, Invalid
from core.time import deadline_cutoff_utc, dhaka_date

DRAFT = "draft"
PUBLISHED = "published"
CLOSED = "closed"

CLOSED_BY_RECRUITER = "closed_by_recruiter"
DEADLINE_PASSED = "deadline_passed"
FULL = "full"
CLOSED_REASONS = (DEADLINE_PASSED, CLOSED_BY_RECRUITER, FULL)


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


def job_is_open(job, now: datetime, hired: int) -> bool:
    """Published, before 18:00 UTC on the deadline date (00:00 Dhaka the next day), not full.

    The same answer serves the public list, the job page and apply (BR1.1, BR1.3).
    """
    return (
        job.status == PUBLISHED and now < deadline_cutoff_utc(job.deadline) and hired < job.openings
    )


def closed_reason(job, now: datetime, hired: int) -> str | None:
    """The one reason a public job does not take applications, or None while open (BR1.2)."""
    if job.status == CLOSED:
        return CLOSED_BY_RECRUITER
    if now >= deadline_cutoff_utc(job.deadline):
        return DEADLINE_PASSED
    if hired >= job.openings:
        return FULL
    return None


def is_reopenable(job, now: datetime, hired: int) -> bool:
    """A job that has been public but no longer takes applications (BR5.2)."""
    return job.status in (PUBLISHED, CLOSED) and not job_is_open(job, now, hired)


def check_close(status: str) -> None:
    """Only a published job can be closed now; a draft or a closed job cannot (BR5.1)."""
    if status != PUBLISHED:
        raise Conflict("Only a published job can be closed.")


def check_reopen_state(job, now: datetime, hired: int) -> None:
    """A draft or a job that is still open cannot be reopened (BR5.2)."""
    if not is_reopenable(job, now, hired):
        raise Conflict("Only a closed job, or one past its deadline or full, can be reopened.")


def check_reopen(
    job, new_deadline: date, new_openings: int | None, hired: int, reserved: int, now: datetime
) -> None:
    """The state first (409), then the new deadline and openings (422), in BR5.5 order."""
    check_reopen_state(job, now, hired)
    if new_deadline < dhaka_date(now):
        raise Invalid("deadline", "The new deadline has passed. Choose today or a later date.")
    openings = job.openings if new_openings is None else new_openings
    if openings < 1:
        raise Invalid("openings", "Enter at least 1 opening.")
    if openings <= hired:
        raise Invalid("openings", f"Openings must be more than the {hired} already hired.")
    check_openings(openings, hired, reserved)
