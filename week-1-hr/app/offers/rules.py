"""Pure offer rules: no database, no clock; `now` is always passed in (contract C5). The
messages are the ones shown.

An offer moves only along TRANSITIONS: Draft -> Sent or Withdrawn; Sent -> Accepted, Declined,
Expired or Withdrawn; Accepted -> Withdrawn; Declined, Expired and Withdrawn are final.
"""

from datetime import datetime

from applications.rules import HIRED
from core.errors import CONSTRAINT_CONFLICTS, Conflict, Invalid
from core.time import deadline_cutoff_utc, dhaka_date
from offers.models import (
    ACCEPTED,
    DECLINED,
    DRAFT,
    EXPIRED,
    REASON_MAX,
    SENT,
    WITHDRAWN,
    Clause,
)

WRONG_STEP_MESSAGE = "An offer can be created only for an applicant at the Offer step."
SALARY_MESSAGE = "Enter a salary between {low:,} and {high:,} BDT, the job's current range."
ONLY_DRAFT_EXPIRY_MESSAGE = "Only a Draft offer's expiry date can change."
ONLY_EXPIRY_MESSAGE = "Only the expiry date can be changed."
SEND_NOT_DRAFT_MESSAGE = "Only a Draft offer can be sent."
EXPIRY_REQUIRED_MESSAGE = "Choose an expiry date before sending the offer."
EXPIRY_PASSED_MESSAGE = "The expiry date has passed. Choose today or a later date (Dhaka time)."
NO_OPENING_MESSAGE = "No opening left on this job."
NOT_SENT_MESSAGE = "A response can be recorded only for a Sent offer."
EXPIRED_RESPONSE_MESSAGE = "This offer has expired, so no response can be recorded."
NOT_WITHDRAWABLE_MESSAGE = "Only a Draft, Sent or Accepted offer can be withdrawn."
EXPIRED_WITHDRAW_MESSAGE = "This offer has expired, so it cannot be withdrawn."
RESPONSE_MESSAGE = "Choose accepted or declined."
REASON_REQUIRED_MESSAGE = "Enter a reason for withdrawing the offer."
REASON_TOO_LONG_MESSAGE = f"Enter a reason of at most {REASON_MAX} characters."

TRANSITIONS = {
    DRAFT: frozenset({SENT, WITHDRAWN}),
    SENT: frozenset({ACCEPTED, DECLINED, EXPIRED, WITHDRAWN}),
    ACCEPTED: frozenset({WITHDRAWN}),
    DECLINED: frozenset(),
    EXPIRED: frozenset(),
    WITHDRAWN: frozenset(),
}
RESPONSES = (ACCEPTED, DECLINED)
# The catalogue as the API lists it: common clauses first, then each type's.
GROUP_ORDER = (Clause.Group.COMMON, Clause.Group.PERMANENT, Clause.Group.CONTRACT)


class OpenOfferExists(Conflict):
    """The applicant already has an open offer: the same answer as the `one_open_offer` index."""

    code, default_message = CONSTRAINT_CONFLICTS["one_open_offer"]


def can_change(status: str, to_status: str) -> bool:
    return to_status in TRANSITIONS[status]


def offer_is_expired(offer, now: datetime) -> bool:
    """A Sent offer is Expired from 18:00 UTC on its expiry date, 00:00 Dhaka the next day."""
    return offer.status == SENT and now >= deadline_cutoff_utc(offer.expires_on)


def status_on_read(offer, now: datetime) -> str:
    """The status every read shows: a Sent offer past its cutoff reads as Expired (BR5.1)."""
    return EXPIRED if offer_is_expired(offer, now) else offer.status


def _in_order(clauses) -> list:
    return sorted(clauses, key=lambda clause: (clause.position, clause.id))


def clauses_for(catalogue, employment_type: str) -> list:
    """The common clauses, then that type's clauses, each group in catalogue order (BR1.4)."""
    common = [clause for clause in catalogue if clause.group == Clause.Group.COMMON]
    typed = [clause for clause in catalogue if clause.group == employment_type]
    return _in_order(common) + _in_order(typed)


def salary_range_text(low: int, high: int) -> str:
    return f"{low:,}–{high:,}"


def snapshot_warnings(application, job) -> list[dict]:
    """The job's current terms that differ from what the applicant applied under (BR2.1).

    Each names the field and both values, salary first, so the screen can say it in words.
    """
    warnings = []
    applied = (application.snapshot_salary_min, application.snapshot_salary_max)
    current = (job.salary_min, job.salary_max)
    if applied != current:
        warnings.append(
            {
                "field": "salary",
                "applied": salary_range_text(*applied),
                "now": salary_range_text(*current),
            }
        )
    if application.snapshot_employment_type != job.employment_type:
        warnings.append(
            {
                "field": "employment_type",
                "applied": application.snapshot_employment_type,
                "now": job.employment_type,
            }
        )
    return warnings


def salary_in_range(salary: int, job) -> bool:
    return job.salary_min <= salary <= job.salary_max


def check_salary(salary: int, job) -> None:
    """BR1.3: the recruiter's salary lies inside the job's current range."""
    if not salary_in_range(salary, job):
        raise Invalid("salary", SALARY_MESSAGE.format(low=job.salary_min, high=job.salary_max))


def reserves_opening(status: str, application_step: str, expires_on, now: datetime) -> bool:
    """BR5.2: a Sent offer before its cutoff, or an Accepted offer whose applicant is not yet
    Hired. A Hired applicant is counted once, in the hired count."""
    if status == SENT:
        return now < deadline_cutoff_utc(expires_on)
    return status == ACCEPTED and application_step != HIRED


def openings_left(openings: int, hired: int, reserved: int) -> int:
    return openings - hired - reserved


def check_opening(openings: int, hired: int, reserved: int) -> None:
    """BR3.3: sending needs one opening left after the hired and reserved ones."""
    if openings_left(openings, hired, reserved) < 1:
        raise Conflict(NO_OPENING_MESSAGE)


def check_send(status: str, expires_on, now: datetime) -> None:
    """BR3.2: only a Draft, with an expiry date not before today in Dhaka."""
    if not can_change(status, SENT):
        raise Conflict(SEND_NOT_DRAFT_MESSAGE)
    if expires_on is None:
        raise Invalid("expires_on", EXPIRY_REQUIRED_MESSAGE)
    if expires_on < dhaka_date(now):
        raise Invalid("expires_on", EXPIRY_PASSED_MESSAGE)


def check_expiry_change(status: str) -> None:
    """BR3.1: only a Draft's expiry date can change."""
    if status != DRAFT:
        raise Conflict(ONLY_DRAFT_EXPIRY_MESSAGE)


def check_response(status: str, response: str) -> None:
    """BR4.1: a response only for a Sent offer; one just stored as Expired says so."""
    if status == EXPIRED:
        raise Conflict(EXPIRED_RESPONSE_MESSAGE)
    if not can_change(status, response):
        raise Conflict(NOT_SENT_MESSAGE)


def check_withdraw(status: str) -> None:
    """BR8.2: a Draft, Sent or Accepted offer can be withdrawn; Expired is final."""
    if status == EXPIRED:
        raise Conflict(EXPIRED_WITHDRAW_MESSAGE)
    if not can_change(status, WITHDRAWN):
        raise Conflict(NOT_WITHDRAWABLE_MESSAGE)
