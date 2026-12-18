"""US3.1 Apply to an open job, plus the apply-level AC2.4.1 and AC2.4.2 carried from U2.

"Today" is Sunday 14 June 2026 in Dhaka (frozen_now). Every request sends a real CSRF
token unless the test is about leaving it out.
"""

from datetime import UTC, datetime
from unittest import mock

import pytest

from applications.tests.support import NUSRAT, apply_api, stored_cvs, upload
from core.errors import Conflict
from core.tests.support import assert_error
from jobs.tests.factories import make_job, make_published_job

BANGLA_NAME = "নুসরাত জাহান"


def _applications():
    from applications.models import Application

    return Application.objects.all()


def test_ac3_1_1_an_open_job_with_name_email_and_a_real_pdf_answers_201_at_step_applied(
    csrf_client, open_job, cv_dir
):
    response = apply_api(csrf_client, open_job.id)

    assert response.status_code == 201, response.content
    body = response.json()
    assert body["step"] == "applied"
    assert body["created_at"] == "2026-06-14T04:00:00Z"
    [application] = _applications()
    assert body["id"] == application.id
    assert (application.job_id, application.step, application.version) == (
        open_job.id,
        "applied",
        1,
    )
    assert application.cv_type == "pdf"
    assert stored_cvs(cv_dir) == [application.cv_file]


def test_ac3_1_2_the_application_keeps_the_jobs_salary_range_and_type_as_its_snapshot(
    csrf_client, open_job
):
    assert apply_api(csrf_client, open_job.id).status_code == 201

    [application] = _applications()
    assert application.snapshot_salary_min == 40000
    assert application.snapshot_salary_max == 60000
    assert application.snapshot_employment_type == "permanent"


def test_ac3_1_3_the_recruiter_changing_salary_or_type_later_leaves_the_snapshot_unchanged(
    csrf_client, open_job, recruiter_client
):
    assert apply_api(csrf_client, open_job.id).status_code == 201

    edited = recruiter_client.patch(
        f"/api/v1/jobs/{open_job.id}",
        {"salary_min": 70000, "salary_max": 90000, "employment_type": "contract"},
        format="json",
    )

    assert edited.status_code == 200
    [application] = _applications()
    snapshot = (
        application.snapshot_salary_min,
        application.snapshot_salary_max,
        application.snapshot_employment_type,
    )
    assert snapshot == (40000, 60000, "permanent")


def test_ac3_1_4_a_bangla_full_name_is_saved_unchanged(csrf_client, open_job):
    response = apply_api(csrf_client, open_job.id, full_name=BANGLA_NAME)

    assert response.status_code == 201
    [application] = _applications()
    assert application.full_name == BANGLA_NAME


def test_ac3_1_5_the_apply_api_takes_only_full_name_email_and_cv_and_ignores_a_phone(
    csrf_client, open_job
):
    response = apply_api(csrf_client, open_job.id, phone="01700000000")

    assert response.status_code == 201
    assert set(response.json()) == {"id", "step", "created_at"}
    [application] = _applications()
    assert "01700000000" not in str(vars(application).values())


@pytest.mark.parametrize("full_name", ["", "   "])
def test_ac3_1_6_an_empty_full_name_answers_422_naming_full_name(
    csrf_client, open_job, full_name, cv_dir
):
    response = apply_api(csrf_client, open_job.id, full_name=full_name)

    body = assert_error(response, 422, "validation_error", "full_name")
    assert set(body["fields"]) == {"full_name"}
    assert not _applications().exists()
    assert stored_cvs(cv_dir) == []


def test_ac3_1_7_a_full_name_of_151_characters_answers_422_naming_full_name(csrf_client, open_job):
    response = apply_api(csrf_client, open_job.id, full_name="ক" * 151)

    assert_error(response, 422, "validation_error", "full_name")
    assert not _applications().exists()


def test_ac3_1_7_edge_a_full_name_of_150_characters_is_accepted(csrf_client, open_job):
    assert apply_api(csrf_client, open_job.id, full_name="ক" * 150).status_code == 201


def test_ac3_1_8_an_email_without_an_at_answers_422_naming_email(csrf_client, open_job):
    response = apply_api(csrf_client, open_job.id, email="nusrat.example.com")

    body = assert_error(response, 422, "validation_error", "email")
    assert set(body["fields"]) == {"email"}


@pytest.mark.parametrize("email", ["@example.com", "nusrat@", "nu@srat@example.com", ""])
def test_ac3_1_8_edge_an_email_without_text_on_both_sides_of_one_at_answers_422(
    csrf_client, open_job, email
):
    assert_error(apply_api(csrf_client, open_job.id, email=email), 422, "validation_error", "email")


def test_ac3_1_9_an_apply_without_a_csrf_token_answers_403_and_saves_nothing(
    csrf_client, open_job, cv_dir
):
    response = apply_api(csrf_client, open_job.id, csrf=False)

    assert_error(response, 403, "csrf_failed")
    assert not _applications().exists()
    assert stored_cvs(cv_dir) == []


def test_ac3_1_10_an_email_of_255_characters_answers_422_naming_email(csrf_client, open_job):
    email = "a" * 243 + "@example.com"
    assert len(email) == 255

    assert_error(apply_api(csrf_client, open_job.id, email=email), 422, "validation_error", "email")


def test_ac3_1_10_edge_an_email_of_254_characters_is_accepted(csrf_client, open_job):
    email = "a" * 242 + "@example.com"
    assert len(email) == 254

    assert apply_api(csrf_client, open_job.id, email=email).status_code == 201


def test_br2_4_every_bad_field_is_named_in_one_422(csrf_client, open_job):
    response = apply_api(csrf_client, open_job.id, full_name="", email="no-at", cv=False)

    body = assert_error(response, 422, "validation_error")
    assert set(body["fields"]) == {"full_name", "email", "cv"}


def test_br2_4_field_checks_come_before_the_open_check(csrf_client, frozen_now):
    closed = make_job(status="closed", published_at=frozen_now)

    response = apply_api(csrf_client, closed.id, full_name="")

    assert_error(response, 422, "validation_error", "full_name")


def test_br1_1_a_job_closed_by_the_recruiter_answers_409_conflict_and_keeps_no_file(
    csrf_client, frozen_now, cv_dir
):
    closed = make_job(status="closed", published_at=frozen_now)

    response = apply_api(csrf_client, closed.id)

    body = assert_error(response, 409, "conflict")
    assert body["message"] == "This job is no longer taking applications."
    assert not _applications().exists()
    assert stored_cvs(cv_dir) == []


def test_br1_1_a_job_past_its_deadline_answers_409_conflict(csrf_client, frozen_now):
    past = make_published_job(frozen_now, deadline="2026-06-13")

    assert_error(apply_api(csrf_client, past.id), 409, "conflict")


def test_br1_1_interim_a_full_job_answers_409_conflict_with_injected_hired_count(
    csrf_client, open_job
):
    # Interim: a job becomes full only through hiring, which arrives in u4-pipeline-screen.
    with mock.patch("applications.selectors.hired_count", return_value=open_job.openings):
        response = apply_api(csrf_client, open_job.id)

    assert_error(response, 409, "conflict")
    assert not _applications().exists()


def test_br1_1_a_draft_job_answers_404_not_found_before_the_field_checks(csrf_client, db):
    draft = make_job()

    assert_error(apply_api(csrf_client, draft.id, full_name=""), 404, "not_found")


def test_br1_1_an_unknown_job_answers_404_not_found(csrf_client, db):
    assert_error(apply_api(csrf_client, 999999), 404, "not_found")


def test_the_apply_api_refuses_a_json_body_with_415(csrf_client, open_job):
    response = csrf_client.post(
        f"/api/v1/public/jobs/{open_job.id}/applications",
        {"full_name": "Nusrat Jahan", "email": NUSRAT},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_client.cookies["csrftoken"].value,
    )

    assert_error(response, 415, "unsupported_media_type")


LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)  # 23:59:59 Dhaka, 14 June
CUTOFF = datetime(2026, 6, 14, 18, 0, 0, tzinfo=UTC)  # 00:00:00 Dhaka, 15 June


def _deadline_job():
    return make_published_job(datetime(2026, 6, 1, 4, 0, tzinfo=UTC), deadline="2026-06-14")


def test_ac2_4_1_accepts_an_application_at_17_59_59_utc_on_the_deadline_date(db):
    from applications.services import ApplyService

    job = _deadline_job()

    application = ApplyService.apply(job.id, "Nusrat Jahan", NUSRAT, upload(), LAST_SECOND)

    assert application.step == "applied"
    assert application.created_at == LAST_SECOND


def test_ac2_4_2_refuses_an_application_at_18_00_00_utc_on_the_deadline_date(db, cv_dir):
    from applications.services import ApplyService

    job = _deadline_job()

    with pytest.raises(Conflict):
        ApplyService.apply(job.id, "Nusrat Jahan", NUSRAT, upload(), CUTOFF)

    assert not _applications().exists()
    assert stored_cvs(cv_dir) == []
