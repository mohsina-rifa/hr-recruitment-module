"""US1.4 Create and edit a draft job."""

from unittest import mock

import pytest

from core.tests.support import assert_error
from jobs.tests.factories import job_payload, make_job

BANGLA_WORDS = "সফটওয়্যার প্রকৌশলী ও তথ্য বিশ্লেষক "


def _create(client, **overrides):
    return client.post("/api/v1/jobs", job_payload(**overrides), format="json")


def _patch(client, job, **changes):
    return client.patch(f"/api/v1/jobs/{job.id}", changes, format="json")


def _job_count():
    from jobs.models import Job

    return Job.objects.count()


def test_ac1_4_1_recruiter_creates_a_job_and_a_draft_is_saved_and_returned_with_201(
    recruiter_client,
):
    from jobs.models import Job

    response = _create(recruiter_client)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "draft"
    assert body["published_at"] is None
    for field, value in job_payload().items():
        assert body[field] == value
    assert Job.objects.get(pk=body["id"]).status == "draft"


def test_ac1_4_2_openings_of_0_answers_422_naming_openings(recruiter_client):
    assert_error(_create(recruiter_client, openings=0), 422, "validation_error", "openings")
    assert _job_count() == 0


def test_ac1_4_3_minimum_salary_above_maximum_answers_422_naming_the_salary_field(
    recruiter_client,
):
    response = _create(recruiter_client, salary_min=90001, salary_max=90000)

    assert_error(response, 422, "validation_error", "salary_min")
    assert _job_count() == 0


def test_ac1_4_4_employment_type_other_than_permanent_or_contract_answers_422(
    recruiter_client,
):
    response = _create(recruiter_client, employment_type="internship")

    assert_error(response, 422, "validation_error", "employment_type")


def test_ac1_4_5_bangla_title_of_exactly_150_characters_is_accepted_and_shown_unchanged(
    recruiter_client,
):
    from jobs.models import Job

    title = (BANGLA_WORDS * 10)[:150]
    assert len(title) == 150

    response = _create(recruiter_client, title=title)

    assert response.status_code == 201
    assert response.json()["title"] == title
    assert Job.objects.get(pk=response.json()["id"]).title == title


def test_ac1_4_6_title_of_151_characters_answers_422_naming_title(recruiter_client):
    assert_error(_create(recruiter_client, title="a" * 151), 422, "validation_error", "title")


def test_ac1_4_7_interim_public_query_excludes_drafts(db, frozen_now):
    from jobs.selectors import public_jobs

    draft = make_job(title="Draft only", deadline="2026-06-30")
    published = make_job(
        title="Open to all", deadline="2026-06-30", status="published", published_at=frozen_now
    )

    listed = list(public_jobs(frozen_now))

    assert published in listed
    assert draft not in listed


def test_ac1_4_8_editing_a_drafts_title_description_and_salary_range_saves_and_answers_200(
    recruiter_client,
):
    job = make_job()
    changes = {
        "title": "Senior Backend Developer",
        "description": "Leads the API work.",
        "salary_min": 80000,
        "salary_max": 120000,
    }

    response = _patch(recruiter_client, job, **changes)

    assert response.status_code == 200
    job.refresh_from_db()
    for field, value in changes.items():
        assert response.json()[field] == value
        assert getattr(job, field) == value


def test_ac1_4_9_description_of_exactly_10000_characters_is_saved(recruiter_client):
    job = make_job()

    response = _patch(recruiter_client, job, description="d" * 10000)

    assert response.status_code == 200
    job.refresh_from_db()
    assert len(job.description) == 10000


def test_ac1_4_10_description_of_10001_characters_answers_422_naming_description(
    recruiter_client,
):
    job = make_job()

    response = _patch(recruiter_client, job, description="d" * 10001)

    assert_error(response, 422, "validation_error", "description")


def test_ac1_4_11_department_of_101_characters_answers_422_naming_department(recruiter_client):
    job = make_job()

    assert_error(
        _patch(recruiter_client, job, department="x" * 101), 422, "validation_error", "department"
    )


def test_ac1_4_12_location_of_101_characters_answers_422_naming_location(recruiter_client):
    job = make_job()

    assert_error(
        _patch(recruiter_client, job, location="x" * 101), 422, "validation_error", "location"
    )


def test_ac1_4_13_interviewer_editing_a_job_answers_403_and_the_job_is_unchanged(
    interviewer_client,
):
    job = make_job(title="Unchanged title")

    response = _patch(interviewer_client, job, title="Interviewer edit")

    assert_error(response, 403, "forbidden")
    job.refresh_from_db()
    assert job.title == "Unchanged title"


def test_ac1_4_14_listing_25_jobs_with_default_page_size_shows_20_and_total_25(
    recruiter_client,
):
    for number in range(25):
        make_job(title=f"Job {number}")

    response = recruiter_client.get("/api/v1/jobs")

    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 25
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert len(body["results"]) == 20


def test_ac1_4_15_page_size_of_101_answers_422_naming_page_size(recruiter_client):
    response = recruiter_client.get("/api/v1/jobs", {"page_size": 101})

    assert_error(response, 422, "validation_error", "page_size")


def test_ac1_4_16_jobs_panel_with_no_jobs_shows_no_jobs_yet_with_the_create_action(
    recruiter_client,
):
    response = recruiter_client.get("/recruiter/")

    assert response.status_code == 200
    html = response.content.decode()
    assert "No jobs yet" in html
    assert 'x-on:click="startCreate"' in html
    assert "Create job" in html


def test_create_with_every_field_missing_answers_422_naming_each_field(recruiter_client):
    response = recruiter_client.post("/api/v1/jobs", {}, format="json")

    body = assert_error(response, 422, "validation_error")
    assert set(body["fields"]) == set(job_payload())


def test_create_with_a_whitespace_only_title_answers_422_naming_title(recruiter_client):
    assert_error(_create(recruiter_client, title="   "), 422, "validation_error", "title")


def test_create_with_a_fractional_salary_answers_422_naming_salary_min(recruiter_client):
    response = _create(recruiter_client, salary_min=1000.5)

    assert_error(response, 422, "validation_error", "salary_min")


def test_create_with_a_negative_salary_answers_422_naming_salary_min(recruiter_client):
    response = _create(recruiter_client, salary_min=-1)

    assert_error(response, 422, "validation_error", "salary_min")


def test_create_with_malformed_json_answers_422_with_non_field_errors(recruiter_client):
    response = recruiter_client.generic(
        "POST", "/api/v1/jobs", "{not json", content_type="application/json"
    )

    assert_error(response, 422, "validation_error", "non_field_errors")


def test_create_with_an_unsupported_content_type_answers_415(recruiter_client):
    response = recruiter_client.generic(
        "POST", "/api/v1/jobs", "title=x", content_type="text/plain"
    )

    assert_error(response, 415, "unsupported_media_type")


def test_delete_on_a_job_answers_405_with_the_allow_header(recruiter_client):
    job = make_job()

    response = recruiter_client.delete(f"/api/v1/jobs/{job.id}")

    assert_error(response, 405, "method_not_allowed")
    assert "PATCH" in response["Allow"]


def test_reading_a_job_answers_200_with_the_job(recruiter_client):
    job = make_job(title="Readable")

    response = recruiter_client.get(f"/api/v1/jobs/{job.id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Readable"


def test_reading_an_unknown_job_answers_404(recruiter_client):
    assert_error(recruiter_client.get("/api/v1/jobs/999999"), 404, "not_found")


def test_editing_an_unknown_job_answers_404(recruiter_client):
    response = recruiter_client.patch("/api/v1/jobs/999999", {"title": "x"}, format="json")

    assert_error(response, 404, "not_found")


def test_editing_the_salary_minimum_above_the_stored_maximum_answers_422(recruiter_client):
    job = make_job(salary_min=10, salary_max=20)

    assert_error(
        _patch(recruiter_client, job, salary_min=21), 422, "validation_error", "salary_min"
    )


def test_lowering_openings_below_hired_plus_reserved_answers_422_naming_openings(
    recruiter_client,
):
    job = make_job(openings=5)
    with (
        mock.patch("applications.selectors.hired_count", return_value=2),
        mock.patch("offers.selectors.reserved_count", return_value=1),
    ):
        refused = _patch(recruiter_client, job, openings=2)
        allowed = _patch(recruiter_client, job, openings=3)

    assert_error(refused, 422, "validation_error", "openings")
    assert allowed.status_code == 200
    job.refresh_from_db()
    assert job.openings == 3


@pytest.mark.parametrize("params", [{"page": 0}, {"page": "x"}, {"page_size": 0}])
def test_listing_with_an_invalid_page_or_page_size_answers_422(recruiter_client, params):
    response = recruiter_client.get("/api/v1/jobs", params)

    assert_error(response, 422, "validation_error", next(iter(params)))


def test_listing_the_second_page_shows_the_remaining_jobs(recruiter_client):
    for number in range(25):
        make_job(title=f"Job {number}")

    body = recruiter_client.get("/api/v1/jobs", {"page": 2}).json()

    assert body["page"] == 2
    assert len(body["results"]) == 5


def test_jobs_panel_lists_existing_jobs_with_their_status_in_words(recruiter_client):
    make_job(title="Listed job")

    html = recruiter_client.get("/recruiter/").content.decode()

    assert "Listed job" in html
    assert "Draft" in html
    assert "No jobs yet" not in html


@pytest.mark.parametrize("page", ["two", "0", "-3", "999"])
def test_jobs_panel_page_fallback_shows_the_first_page_for_a_bad_or_out_of_range_page(
    recruiter_client, page
):
    for number in range(21):
        make_job(title=f"Job {number:02d}")

    response = recruiter_client.get("/recruiter/", {"page": page})

    assert response.status_code == 200
    html = response.content.decode()
    assert "Page 1, 21 jobs" in html
    assert "Job 20" in html
    assert "No jobs yet" not in html
    assert 'href="?page=2"' in html
