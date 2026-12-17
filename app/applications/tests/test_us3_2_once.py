"""US3.2 Apply only once per job.

AC3.2.2 and AC3.2.3 need the Rejected and Withdrawn steps, which u4-pipeline-screen
adds; here interim tests set the step in the database and show that the constraint
already refuses the second application. AC3.2.5 runs two real requests at once.
"""

import threading

import pytest
from django.db import connection
from rest_framework.test import APIClient

from applications.tests.support import NUSRAT, apply_api, stored_cvs
from core.tests.support import FROZEN_NOW, assert_error
from jobs.tests.factories import make_published_job


def _count(job):
    from applications.models import Application

    return Application.objects.filter(job=job).count()


def test_ac3_2_1_the_same_email_in_another_case_with_a_trailing_space_answers_409(
    csrf_client, open_job
):
    assert apply_api(csrf_client, open_job.id, email=NUSRAT).status_code == 201

    response = apply_api(csrf_client, open_job.id, email="Nusrat@Example.com ")

    assert_error(response, 409, "duplicate_application")
    assert _count(open_job) == 1


def _apply_then_set_step(csrf_client, job, step):
    from applications.models import Application

    assert apply_api(csrf_client, job.id).status_code == 201
    Application.objects.filter(job=job).update(step=step)


def test_ac3_2_2_interim_rejected_applicant_cannot_apply_again_by_constraint(csrf_client, open_job):
    _apply_then_set_step(csrf_client, open_job, "rejected")

    assert_error(apply_api(csrf_client, open_job.id), 409, "duplicate_application")
    assert _count(open_job) == 1


def test_ac3_2_3_interim_withdrawn_applicant_cannot_apply_again_by_constraint(
    csrf_client, open_job
):
    _apply_then_set_step(csrf_client, open_job, "withdrawn")

    assert_error(apply_api(csrf_client, open_job.id), 409, "duplicate_application")
    assert _count(open_job) == 1


def test_ac3_2_4_the_same_person_applying_to_another_job_is_accepted(
    csrf_client, open_job, frozen_now
):
    job_b = make_published_job(frozen_now, title="QA Engineer")
    assert apply_api(csrf_client, open_job.id).status_code == 201

    response = apply_api(csrf_client, job_b.id)

    assert response.status_code == 201
    assert (_count(open_job), _count(job_b)) == (1, 1)


@pytest.mark.django_db(transaction=True)
def test_ac3_2_5_two_identical_applications_at_the_same_moment_save_exactly_one(frozen_now, cv_dir):
    job = make_published_job(FROZEN_NOW, deadline="2026-12-31")
    start = threading.Barrier(2)
    responses = []

    def send():
        client = APIClient(enforce_csrf_checks=True)
        client.get("/login")
        try:
            start.wait(timeout=5)
            responses.append(apply_api(client, job.id))
        finally:
            connection.close()

    threads = [threading.Thread(target=send) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(response.status_code for response in responses) == [201, 409]
    refused = next(response for response in responses if response.status_code == 409)
    assert_error(refused, 409, "duplicate_application")
    assert _count(job) == 1
    assert len(stored_cvs(cv_dir)) == 1


def test_ac3_2_6_a_refused_duplicate_leaves_no_cv_file_behind(csrf_client, open_job, cv_dir):
    from applications.models import Application

    assert apply_api(csrf_client, open_job.id).status_code == 201
    kept = Application.objects.get().cv_file

    assert apply_api(csrf_client, open_job.id).status_code == 409

    assert stored_cvs(cv_dir) == [kept]
