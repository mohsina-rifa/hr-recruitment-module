"""Read-side queries owned by the Applications area."""


def hired_count(job_id: int) -> int:
    """Number of applications for the job at step Hired.

    Returns 0 in u1-foundation, which has no applications yet. u4-pipeline-screen
    replaces this with the real count (contract C5); Jobs already calls it for the
    openings floor, so nothing else changes when it does.
    """
    return 0
