"""NFR7.7-NFR7.9 with real database connections in threads: duplicates at the same moment,
an apply racing a close of the same job, and an apply waiting too long for the job lock."""

import threading

import pytest
from django.db import connection

from applications.services import ApplyService
from applications.tests.support import NUSRAT, stored_cvs, upload
from core.errors import Conflict, TryAgain
from core.tests.support import FROZEN_NOW, job_row_locked
from jobs.tests.factories import make_published_job

pytestmark = pytest.mark.django_db(transaction=True)


def _run_together(*actions):
    """Start every action at the same moment in its own thread; return what each raised."""
    start = threading.Barrier(len(actions))
    errors = [None] * len(actions)

    def run(index, action):
        try:
            start.wait(timeout=5)
            action()
        except Exception as exc:
            # Kept and checked by the test: an exception in a thread would otherwise be lost.
            errors[index] = exc
        finally:
            connection.close()

    threads = [threading.Thread(target=run, args=item) for item in enumerate(actions)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return errors


def _apply(job_id):
    return ApplyService.apply(job_id, "Nusrat Jahan", NUSRAT, upload(), FROZEN_NOW)


def _job():
    return make_published_job(FROZEN_NOW, deadline="2026-12-31")


def test_nfr7_8_two_identical_service_calls_at_once_save_one_and_keep_one_file(cv_dir):
    from django.db import IntegrityError

    from applications.models import Application

    job = _job()

    errors = _run_together(lambda: _apply(job.id), lambda: _apply(job.id))

    # The constraint decides; the API answers this error with 409 duplicate_application.
    assert [type(error) for error in errors if error] == [IntegrityError]
    [application] = Application.objects.filter(job=job)
    assert stored_cvs(cv_dir) == [application.cv_file]


def test_nfr7_7_an_apply_and_a_close_of_one_job_at_once_end_consistently(recruiter, cv_dir):
    from applications.models import Application
    from jobs import services as job_services
    from jobs.models import Job

    job = _job()

    apply_error, close_error = _run_together(
        lambda: _apply(job.id),
        lambda: job_services.close_job(job_id=job.id, actor=recruiter, now=FROZEN_NOW),
    )

    assert close_error is None
    assert Job.objects.get(pk=job.pk).status == "closed"
    # The lock decides the order: the apply ran first and was saved, or it ran after the
    # close and was refused with nothing kept.
    applications = list(Application.objects.filter(job=job))
    if apply_error is None:
        assert len(applications) == 1
        assert stored_cvs(cv_dir) == [applications[0].cv_file]
    else:
        assert isinstance(apply_error, Conflict)
        assert applications == []
        assert stored_cvs(cv_dir) == []


def test_nfr7_9_an_apply_waiting_more_than_5_seconds_for_the_job_lock_is_try_again(cv_dir):
    from applications.models import Application

    job = _job()

    with job_row_locked(job.pk), pytest.raises(TryAgain):
        _apply(job.id)

    assert not Application.objects.exists()
    assert stored_cvs(cv_dir) == []
