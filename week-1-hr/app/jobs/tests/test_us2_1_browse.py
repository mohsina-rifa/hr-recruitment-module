"""US2.1 Browse open jobs, plus the U1 criteria that needed the public list (AC1.1.1, AC1.5.1).

"Today" is Sunday 14 June 2026 in Dhaka (frozen_now). AC2.1.6-AC2.1.8 need a real
browser and are in e2e/tests/public-jobs.spec.ts.
"""

from datetime import timedelta
from unittest import mock

import pytest

from core.tests.support import assert_error
from jobs.tests.factories import make_job, make_published_job

LIST_API = "/api/v1/public/jobs"


@pytest.fixture
def page_client(client):
    # A failing page must answer like a real server: a 500 page, not a test-side exception.
    client.raise_request_exception = False
    return client


def _ids(response):
    return [job["id"] for job in response.json()["results"]]


def test_ac2_1_1_only_published_open_jobs_are_listed(db, api_client, frozen_now):
    open_job = make_published_job(frozen_now, title="Open job")
    make_job(title="Draft job")
    make_job(title="Closed job", status="closed", published_at=frozen_now)
    make_published_job(frozen_now, title="Past deadline job", deadline="2026-06-13")

    response = api_client.get(LIST_API)

    assert response.status_code == 200
    assert _ids(response) == [open_job.id]
    assert response.json()["results"][0]["is_open"] is True
    assert response.json()["results"][0]["closed_reason"] is None
    assert response.json()["count"] == 1


def test_ac2_1_1_job_list_page_shows_only_published_open_jobs(db, client, frozen_now):
    make_published_job(frozen_now, title="Open job on the page")
    make_job(title="Draft job on the page")
    make_job(title="Closed job on the page", status="closed", published_at=frozen_now)

    page = client.get("/").content.decode()

    assert "Open job on the page" in page
    assert "Draft job on the page" not in page
    assert "Closed job on the page" not in page


def test_ac2_1_2_page_2_of_25_open_jobs_shows_5_with_total_count_25(db, api_client, frozen_now):
    for number in range(25):
        make_published_job(frozen_now - timedelta(minutes=number), title=f"Job {number}")

    response = api_client.get(LIST_API, {"page": 2})

    assert response.status_code == 200
    body = response.json()
    assert (body["count"], body["page"], body["page_size"]) == (25, 2, 20)
    assert [job["title"] for job in body["results"]] == [f"Job {n}" for n in range(20, 25)]


def test_ac2_1_2_job_list_page_2_shows_the_last_5_jobs_and_the_total(db, client, frozen_now):
    for number in range(25):
        make_published_job(frozen_now - timedelta(minutes=number), title=f"Paged job {number:02d}")

    page = client.get("/", {"page": 2}).content.decode()

    assert page.count('data-testid="job-card"') == 5
    assert "Paged job 24" in page
    assert "Paged job 19" not in page
    assert "25 open jobs" in page


def test_ac2_1_3_page_size_of_101_answers_422_naming_page_size(db, api_client, frozen_now):
    assert_error(api_client.get(LIST_API, {"page_size": 101}), 422, "validation_error", "page_size")


def test_ac2_1_4_page_0_answers_422_naming_page(db, api_client, frozen_now):
    assert_error(api_client.get(LIST_API, {"page": 0}), 422, "validation_error", "page")


def test_ac2_1_4_job_list_page_with_page_0_shows_the_message_beside_the_form(
    db, client, frozen_now
):
    response = client.get("/", {"page": 0})

    assert response.status_code == 422
    assert 'id="page-error"' in response.content.decode()


def test_ac2_1_5_no_open_jobs_shows_an_empty_state_message(db, client, api_client, frozen_now):
    make_job(title="Only a draft")

    response = client.get("/")

    assert response.status_code == 200
    assert "There are no open jobs right now." in response.content.decode()
    assert api_client.get(LIST_API).json() == {
        "count": 0,
        "page": 1,
        "page_size": 20,
        "results": [],
    }


def test_ac2_1_9_server_failure_on_the_list_shows_a_plain_error_page(db, page_client, frozen_now):
    failure = RuntimeError("internal detail that must never reach the visitor")
    with mock.patch("jobs.selectors.public_jobs", side_effect=failure):
        response = page_client.get("/")

    assert response.status_code == 500
    page = response.content.decode()
    assert "Something went wrong on our side" in page
    for leak in ("Traceback", "RuntimeError", "internal detail"):
        assert leak not in page


def test_ac2_1_9_server_failure_on_the_list_api_answers_500_with_the_error_body(
    db, api_client, frozen_now
):
    with mock.patch("jobs.selectors.public_jobs", side_effect=RuntimeError("internal detail")):
        response = api_client.get(LIST_API)

    body = assert_error(response, 500, "server_error")
    assert "internal detail" not in response.content.decode()
    assert set(body) == {"status", "code", "message", "request_id"}


def test_ac2_1_10_jobs_with_the_same_published_time_are_ordered_by_id_newest_first(
    db, api_client, frozen_now
):
    older = make_published_job(frozen_now - timedelta(hours=1), title="Older")
    tied = [make_published_job(frozen_now, title=f"Tied {n}") for n in range(3)]

    first = _ids(api_client.get(LIST_API))
    second = _ids(api_client.get(LIST_API))

    assert first == [job.id for job in reversed(tied)] + [older.id]
    assert first == second


def test_ac1_1_1_job_list_answers_at_root(db, client, frozen_now):
    make_published_job(frozen_now, title="Seeded looking job")

    response = client.get("/")

    assert response.status_code == 200
    page = response.content.decode()
    assert "<h1" in page
    assert "Open jobs" in page
    assert "Seeded looking job" in page


def test_ac1_5_1_published_job_appears_in_public_list(recruiter_client, client, frozen_now):
    draft = make_job(title="Published today", deadline="2026-06-14")

    published = recruiter_client.post(f"/api/v1/jobs/{draft.id}/publish")

    assert published.status_code == 200
    assert _ids(client.get(LIST_API)) == [draft.id]
    assert "Published today" in client.get("/").content.decode()


def test_br6_1_seed_adds_a_job_closed_by_hand_and_one_past_its_deadline(db, settings, client):
    from django.core.management import call_command

    from audit.models import AuditEntry
    from core import time as clock
    from jobs.models import Job

    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = "Invented-Seed-Pass-1"

    call_command("seed")

    closed = Job.objects.get(title="Office Administrator")
    past = Job.objects.get(title="Graphic Designer")
    assert closed.status == "closed"
    assert AuditEntry.objects.filter(action="job.closed", target_id=closed.id).count() == 1
    assert past.status == "published"
    assert past.deadline < clock.dhaka_date(clock.now_utc())
    page = client.get("/").content.decode()
    assert "Customer Support Lead" in page
    assert "Office Administrator" not in page
    assert "Graphic Designer" not in page


def _seed(settings):
    from django.core.management import call_command

    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = "Invented-Seed-Pass-1"
    call_command("seed")


def _job_rows_and_audit_count():
    from audit.models import AuditEntry
    from jobs.models import Job

    # Job audit entries only: since u4 the seed also moves seeded applicants, which audits them.
    return (
        list(Job.objects.order_by("id").values()),
        AuditEntry.objects.filter(target_type="job").count(),
    )


def test_br6_1_seed_run_a_second_time_leaves_every_job_row_unchanged(db, settings):
    _seed(settings)
    before = _job_rows_and_audit_count()

    _seed(settings)

    assert _job_rows_and_audit_count() == before


def test_br6_1_seed_on_a_database_with_a_u1_job_and_an_edited_job_adds_and_changes_nothing(
    db, settings, frozen_now
):
    from jobs.models import Job

    # As left by the U1 seed: published jobs only, one of them edited by a recruiter.
    make_published_job(frozen_now, title="Backend Developer (Python)")
    edited = make_published_job(frozen_now, title="Customer Support Lead")
    Job.objects.filter(pk=edited.pk).update(title="Support Team Lead", openings=3)
    before = _job_rows_and_audit_count()

    _seed(settings)

    assert _job_rows_and_audit_count() == before
    assert not Job.objects.filter(title__in=["Office Administrator", "Graphic Designer"]).exists()


def test_job_list_page_with_a_bad_page_size_answers_422_with_the_message(db, client, frozen_now):
    response = client.get("/", {"page_size": "lots"})

    assert response.status_code == 422
    assert 'id="page_size-error"' in response.content.decode()


def test_job_list_page_links_each_job_to_its_own_page(db, client, frozen_now):
    job = make_published_job(frozen_now, title="Linked job")

    page = client.get("/").content.decode()

    assert f'href="/jobs/{job.id}"' in page
