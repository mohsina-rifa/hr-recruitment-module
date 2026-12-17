"""NFR7.2 with two real database connections: a publish that waits too long on the job row
lock answers 409 try_again and changes nothing."""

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
