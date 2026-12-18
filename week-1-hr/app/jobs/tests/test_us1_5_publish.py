"""US1.5 Publish a job. "Today" is Sunday 14 June 2026 in Dhaka (frozen_now)."""

from datetime import date

from core.tests.support import assert_error
from jobs.tests.factories import make_job


def _publish(client, job):
    return client.post(f"/api/v1/jobs/{job.id}/publish")


def test_ac1_5_1_interim_publish_sets_published_and_published_at_and_public_query_includes_it(
    recruiter_client, recruiter, frozen_now
):
    from audit.models import AuditEntry
    from jobs.selectors import public_jobs

    job = make_job(deadline="2026-06-14")

    response = _publish(recruiter_client, job)

    assert response.status_code == 200
    assert response.json()["status"] == "published"
    assert response.json()["published_at"] == "2026-06-14T04:00:00Z"
    job.refresh_from_db()
    assert job.status == "published"
    assert job.published_at == frozen_now
    assert job in list(public_jobs(frozen_now))
    entry = AuditEntry.objects.get(action="job.published")
    assert (entry.actor, entry.target_type, entry.target_id) == (recruiter, "job", job.id)
    assert entry.details == {"status": "published"}


def test_ac1_5_2_publish_with_yesterday_deadline_answers_422_deadline_and_stays_draft(
    recruiter_client, frozen_now
):
    job = make_job(deadline="2026-06-13")

    response = _publish(recruiter_client, job)

    assert_error(response, 422, "validation_error", "deadline")
    job.refresh_from_db()
    assert job.status == "draft"
    assert job.published_at is None


def test_ac1_5_3_changing_a_published_jobs_deadline_to_the_past_answers_422_and_keeps_it(
    recruiter_client, frozen_now
):
    job = make_job(deadline="2026-06-20", status="published", published_at=frozen_now)

    response = recruiter_client.patch(
        f"/api/v1/jobs/{job.id}", {"deadline": "2026-06-13"}, format="json"
    )

    assert_error(response, 422, "validation_error", "deadline")
    job.refresh_from_db()
    assert job.deadline == date(2026, 6, 20)


def test_ac1_5_4_publishing_a_published_job_again_answers_409_and_nothing_changes(
    recruiter_client, frozen_now
):
    from audit.models import AuditEntry

    first = _publish(recruiter_client, make_job(deadline="2026-06-20"))
    job_id = first.json()["id"]

    second = recruiter_client.post(f"/api/v1/jobs/{job_id}/publish")

    assert_error(second, 409, "conflict")
    assert recruiter_client.get(f"/api/v1/jobs/{job_id}").json() == first.json()
    assert AuditEntry.objects.filter(action="job.published").count() == 1


def test_ac1_5_5_interviewer_trying_to_publish_answers_403_and_the_job_stays_draft(
    interviewer_client, frozen_now
):
    job = make_job(deadline="2026-06-20")

    response = _publish(interviewer_client, job)

    assert_error(response, 403, "forbidden")
    job.refresh_from_db()
    assert job.status == "draft"


def test_changing_a_published_jobs_deadline_to_today_is_allowed(recruiter_client, frozen_now):
    job = make_job(deadline="2026-06-20", status="published", published_at=frozen_now)

    response = recruiter_client.patch(
        f"/api/v1/jobs/{job.id}", {"deadline": "2026-06-14"}, format="json"
    )

    assert response.status_code == 200
    assert response.json()["deadline"] == "2026-06-14"


def test_a_draft_may_keep_a_past_deadline_until_it_is_published(recruiter_client, frozen_now):
    job = make_job(deadline="2026-06-20")

    response = recruiter_client.patch(
        f"/api/v1/jobs/{job.id}", {"deadline": "2026-06-01"}, format="json"
    )

    assert response.status_code == 200


def test_publishing_an_unknown_job_answers_404(recruiter_client, frozen_now):
    assert_error(recruiter_client.post("/api/v1/jobs/999999/publish"), 404, "not_found")
