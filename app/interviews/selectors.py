"""Read-side queries owned by the Interviews area."""


def has_completed_interview(application_id: int) -> bool:
    """Whether the application has a completed interview: the gate for Interview -> Offer.

    Answers False in u4-pipeline-screen, which has no interviews yet, so the pipeline
    refuses Interview -> Offer with its explaining message. u5-interviews replaces this
    with the real check (contract C7); the pipeline already calls it, so nothing else
    changes when it does.
    """
    return False
