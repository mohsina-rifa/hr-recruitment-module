"""BR6.1, NFR12.10: the seed adds invented applications through ApplyService, and only when no
application exists; otherwise it adds, changes and deletes nothing."""

from unittest import mock

import pytest
from django.core.management import call_command

from applications.services import ApplyService
from applications.tests.support import NUSRAT, stored_cvs, upload
from core.tests.support import FROZEN_NOW
from jobs.tests.factories import make_published_job


@pytest.fixture
def seed(settings):
    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = "Invented-Seed-Pass-1"
    return lambda: call_command("seed", stdout=mock.MagicMock())


def _rows_and_files(cv_dir):
    from applications.models import Application

    return list(Application.objects.order_by("id").values()), stored_cvs(cv_dir)


def test_br6_1_the_first_seed_applies_through_the_service_at_step_applied(db, seed, cv_dir):
    from applications.models import Application
    from applications.seed import SEED_APPLICATIONS

    with mock.patch.object(ApplyService, "apply", wraps=ApplyService.apply) as apply:
        seed()

    applications = list(Application.objects.all())
    assert apply.call_count == len(SEED_APPLICATIONS) == len(applications) == 3
    assert {application.step for application in applications} == {"applied"}
    assert {application.cv_type for application in applications} == {"pdf", "docx"}
    assert sorted(stored_cvs(cv_dir)) == sorted(app.cv_file for app in applications)
    assert any(application.full_name == "নুসরাত জাহান" for application in applications)


def test_br6_1_a_second_seed_changes_no_application_and_no_cv_file(db, seed, cv_dir):
    seed()
    before = _rows_and_files(cv_dir)

    seed()

    assert _rows_and_files(cv_dir) == before


def test_br6_1_a_database_with_an_application_gets_no_seed_applications(db, seed, cv_dir):
    job = make_published_job(FROZEN_NOW, title="Backend Developer (Python)", deadline="2099-12-31")
    ApplyService.apply(job.id, "Nusrat Jahan", NUSRAT, upload(), FROZEN_NOW)
    before = _rows_and_files(cv_dir)

    seed()

    assert _rows_and_files(cv_dir) == before


def test_br6_1_a_seeded_job_that_is_no_longer_open_gets_no_application(db, seed, cv_dir):
    from applications.models import Application
    from jobs.models import Job

    # Seeded before U3 (jobs only), then the recruiter closed one of the seeded jobs.
    seed_jobs_only = mock.patch("applications.seed.seed_applications", return_value=0)
    with seed_jobs_only:
        seed()
    Job.objects.filter(title="Customer Support Lead").update(status="closed")

    seed()

    titles = set(Application.objects.values_list("job__title", flat=True))
    assert titles == {"Backend Developer (Python)"}
