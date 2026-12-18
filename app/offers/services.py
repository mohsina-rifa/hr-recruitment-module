"""Write-side operations owned by the Offers area."""

from datetime import datetime


def withdraw_open_offer(application_id: int, actor, now: datetime) -> bool:
    """Withdraw the application's open offer, if any, and say whether one was withdrawn.

    Called by the pipeline inside its transaction on a move to Rejected or Withdrawn and
    on Offer -> Interview. Answers False in u4-pipeline-screen, which has no offers yet;
    u6-offers replaces it with the real withdrawal (contract C8).
    """
    return False
