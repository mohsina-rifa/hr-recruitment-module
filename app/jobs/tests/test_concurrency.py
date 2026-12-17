"""NFR7.2 and NFR7.4 with real database connections: a publish that waits too long on the job
row lock answers 409 try_again and changes nothing, and a close and a reopen of one job at the
same time run one after the other."""

import threading

import pytest
from django.db import connection, transaction

from core.tests.support import assert_error
from jobs.tests.factories import make_job


@pytest.mark.django_db(transaction=True)
def test_publish_waiting_more_than_5_seconds_for_the_job_lock_answers_409_try_again(
    recruiter_client,
):
    from jobs.models import Job

    job = make_job(deadline="2099-12-31")
    row_locked = threading.Event()
    release = threading.Event()

    def hold_job_lock():
        try:
            with transaction.atomic():
                Job.objects.select_for_update().get(pk=job.pk)
                row_locked.set()
                release.wait(timeout=15)
        finally:
            connection.close()

    holder = threading.Thread(target=hold_job_lock)
    holder.start()
    assert row_locked.wait(timeout=5)
    try:
        response = recruiter_client.post(f"/api/v1/jobs/{job.id}/publish")
    finally:
        release.set()
        holder.join()

    assert_error(response, 409, "try_again")
    job.refresh_from_db()
    assert job.status == "draft"


@pytest.mark.django_db(transaction=True)
def test_close_and_reopen_of_one_job_at_the_same_time_end_in_one_consistent_state(recruiter):
    """NFR7.4: the job row lock makes the two changes run one after the other."""
    from datetime import UTC, date, datetime

    from audit.models import AuditEntry
    from jobs import services
    from jobs.models import Job

    now = datetime(2026, 6, 14, 4, 0, tzinfo=UTC)
    # Published but past its deadline: both close and reopen are allowed on it.
    job = make_job(deadline="2026-06-13", status="published", published_at=now)
    start = threading.Barrier(2)
    failures = []

    def run(change):
        try:
            start.wait(timeout=5)
            change()
        except Exception as exc:
            # Kept and checked below: an exception in a thread would otherwise be lost.
            failures.append(exc)
        finally:
            connection.close()

    changes = [
        lambda: services.close_job(job_id=job.id, actor=recruiter, now=now),
        lambda: services.reopen_job(
            job_id=job.id, actor=recruiter, deadline=date(2026, 6, 20), openings=None, now=now
        ),
    ]
    threads = [threading.Thread(target=run, args=(change,)) for change in changes]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert failures == []
    job = Job.objects.get(pk=job.pk)
    entries = list(AuditEntry.objects.filter(target_id=job.id).order_by("id"))
    assert sorted(entry.action for entry in entries) == ["job.closed", "job.reopened"]
    # Whichever ran last decides the status, and the deadline is the reopened one either way.
    last_status = {"job.closed": "closed", "job.reopened": "published"}[entries[-1].action]
    assert job.status == last_status
    assert job.deadline == date(2026, 6, 20)
