"""Read-side queries owned by the Offers area."""

from datetime import datetime


def reserved_count(job_id: int, now: datetime) -> int:
    """Openings reserved by offers for the job at the instant `now`.

    Returns 0 in u1-foundation, which has no offers yet. u6-offers replaces this
    with the SRS rule (Sent offers before their cutoff plus Accepted offers whose
    applicant is not yet Hired; contract C5). `now` is part of the signature
    already so callers never change.
    """
    return 0
