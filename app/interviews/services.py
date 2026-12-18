"""Write-side operations owned by the Interviews area."""

from datetime import datetime


def cancel_scheduled(application_id: int, actor, now: datetime) -> int:
    """Cancel the application's Scheduled interviews and return how many were cancelled.

    Called by the pipeline inside its transaction when an applicant leaves Interview.
    Answers 0 in u4-pipeline-screen, which has no interviews yet; u5-interviews replaces
    it with the real cancellation and its audit entry (contract C7).
    """
    return 0
