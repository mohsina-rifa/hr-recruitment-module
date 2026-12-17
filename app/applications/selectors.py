"""Read-side queries owned by the Applications area."""

from django.db.models import IntegerField, Value


def hired_count(job_id: int) -> int:
    """Number of applications for the job at step Hired.

    Returns 0 in u1-foundation, which has no applications yet. u4-pipeline-screen
    replaces this with the real count (contract C5); Jobs already calls it for the
    openings floor, so nothing else changes when it does.
    """
    return 0


def hired_count_subquery():
    """The hired count as a query expression, so the public list tests "full" in SQL.

    A constant 0 until u4-pipeline-screen, which replaces it with a grouped count of
    the job's applications at step Hired (correlated on the outer job's id). It must
    always agree with hired_count().
    """
    return Value(0, output_field=IntegerField())
