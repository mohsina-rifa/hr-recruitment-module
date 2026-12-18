"""US2.5 Reopen a closed job, and closing a job now (BR5.1-BR5.5).

"Today" is Sunday 14 June 2026 in Dhaka (frozen_now). A job "closed at its deadline"
is a published job whose deadline, 13 June, has passed. AC2.5.4's application
itself is sent in u3-apply; here the reopened job is shown to be open again.
"""

from datetime import UTC, date, datetime
from unittest import mock

import pytest
from rest_framework.test import APIClient

from core.tests.support import assert_error
from jobs.tests.factories import make_job, make_published_job

EARLIER = datetime(2026, 6, 1, 4, 0, tzinfo=UTC)


def _close(client, job_id, **extra):
    return client.post(f"/api/v1/jobs/{job_id}/close", **extra)


def _reopen(client, job_id, body, **extra):
    return client.post(f"/api/v1/jobs/{job_id}/reopen", body, format="json", **extra)


def _expired_job(**overrides):
    return make_published_job(EARLIER, deadline="2026-06-13", openings=2, **overrides)


@pytest.fixture
def csrf_recruiter_client(recruiter):
    # Checks CSRF the way a browser session is checked.
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(recruiter)
    return client


@pytest.fixture
def csrf_interviewer_client(interviewer):
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(interviewer)
    return client


def _csrf_token(client):
    client.get("/recruiter/")
    return client.cookies["csrftoken"].value


def _audit(action):
    from audit.models import AuditEntry

    return list(AuditEntry.objects.filter(action=action))


# --- reopen (US2.5) -------------------------------------------------------------------


def test_ac2_5_1_job_closed_at_its_deadline_reopened_with_20_june_is_published_and_open(
    recruiter_client, api_client, frozen_now
):
    job = _expired_job(title="Reopen me")

    response = _reopen(recruiter_client, job.id, {"deadline": "2026-06-20"})

    assert response.status_code == 200, response.content
    body = response.json()
    assert (body["status"], body["deadline"], body["openings"]) == ("published", "2026-06-20", 2)
    assert body["published_at"] == "2026-06-14T04:00:00Z"
    public = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    assert (public["is_open"], public["closed_reason"]) == (True, None)
    listed = api_client.get("/api/v1/public/jobs").json()["results"]
    assert [item["id"] for item in listed] == [job.id]


def test_ac2_5_1_a_job_closed_by_hand_can_be_reopened_with_more_openings(
    recruiter_client, frozen_now
):
    job = make_job(status="closed", published_at=EARLIER, openings=1)

    response = _reopen(recruiter_client, job.id, {"deadline": "2026-06-14", "openings": 3})

    assert response.status_code == 200, response.content
    job.refresh_from_db()
    assert (job.status, job.deadline, job.openings) == ("published", date(2026, 6, 14), 3)
    assert job.published_at == frozen_now


def test_ac2_5_2_reopening_with_13_june_answers_422_naming_deadline_and_it_stays_closed(
    recruiter_client, api_client, frozen_now
):
    job = _expired_job()

    response = _reopen(recruiter_client, job.id, {"deadline": "2026-06-13"})

    assert_error(response, 422, "validation_error", "deadline")
    job.refresh_from_db()
    assert (job.status, job.deadline, job.published_at) == ("published", date(2026, 6, 13), EARLIER)
    assert api_client.get(f"/api/v1/public/jobs/{job.id}").json()["is_open"] is False
    assert _audit("job.reopened") == []


def test_ac2_5_3_interim_reopen_refused_when_full_with_injected_counts(
    recruiter_client, frozen_now
):
    # Interim: hired applicants exist only from u6-offers, which runs the named AC2.5.3.
    job = make_job(status="closed", published_at=EARLIER, openings=1)

    with mock.patch("applications.selectors.hired_count", return_value=1):
        response = _reopen(recruiter_client, job.id, {"deadline": "2026-06-20"})

    assert_error(response, 422, "validation_error", "openings")
    job.refresh_from_db()
    assert (job.status, job.deadline) == ("closed", date(2026, 12, 31))
    assert _audit("job.reopened") == []


def test_reopen_with_openings_below_hired_plus_reserved_answers_422_naming_openings(
    recruiter_client, frozen_now
):
    job = make_job(status="closed", published_at=EARLIER, openings=5)

    with (
        mock.patch("applications.selectors.hired_count", return_value=1),
        mock.patch("offers.selectors.reserved_count", return_value=2),
    ):
        response = _reopen(recruiter_client, job.id, {"deadline": "2026-06-20", "openings": 2})

    assert_error(response, 422, "validation_error", "openings")
    job.refresh_from_db()
    assert (job.status, job.openings) == ("closed", 5)


def test_ac2_5_4_a_job_reopened_today_is_open_until_its_new_deadline_ends(
    recruiter_client, api_client, monkeypatch, frozen_now
):
    from core import time as clock

    job = _expired_job()
    assert _reopen(recruiter_client, job.id, {"deadline": "2026-06-20"}).status_code == 200

    last_second = datetime(2026, 6, 20, 17, 59, 59, tzinfo=UTC)
    monkeypatch.setattr(clock, "now_utc", lambda: last_second)
    still_open = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    monkeypatch.setattr(clock, "now_utc", lambda: datetime(2026, 6, 20, 18, 0, tzinfo=UTC))
    after_cutoff = api_client.get(f"/api/v1/public/jobs/{job.id}").json()

    assert still_open["is_open"] is True
    assert (after_cutoff["is_open"], after_cutoff["closed_reason"]) == (False, "deadline_passed")


def test_ac2_5_5_an_interviewer_calling_reopen_answers_403(interviewer_client, frozen_now):
    job = _expired_job()

    response = _reopen(interviewer_client, job.id, {"deadline": "2026-06-20"})

    assert_error(response, 403, "forbidden")
    job.refresh_from_db()
    assert job.deadline == date(2026, 6, 13)


def test_ac2_5_5_an_interviewer_without_a_csrf_token_still_answers_403_forbidden(
    csrf_interviewer_client, frozen_now
):
    # BR5.5 order: the role is checked before the CSRF token.
    job = _expired_job()

    assert_error(
        _reopen(csrf_interviewer_client, job.id, {"deadline": "2026-06-20"}), 403, "forbidden"
    )
    assert_error(_close(csrf_interviewer_client, job.id), 403, "forbidden")


def test_ac2_5_6_reopening_is_recorded_in_the_audit_trail_with_who_and_when(
    recruiter_client, recruiter, frozen_now
):
    job = make_job(status="closed", published_at=EARLIER, deadline="2026-06-10")
    before = datetime.now(UTC)

    _reopen(recruiter_client, job.id, {"deadline": "2026-06-20", "openings": 4})

    [entry] = _audit("job.reopened")
    assert (entry.actor, entry.target_type, entry.target_id) == (recruiter, "job", job.id)
    # The audit trail stamps its own entries with the time they were written (u1 Audit).
    assert before <= entry.created_at <= datetime.now(UTC)
    assert entry.details == {
        "status": {"from": "closed", "to": "published"},
        "deadline": {"from": "2026-06-10", "to": "2026-06-20"},
        "openings": {"from": 2, "to": 4},
    }


@pytest.mark.parametrize("body_openings", [{}, {"openings": 2}], ids=["not_given", "unchanged"])
def test_ac2_5_6_reopen_audit_leaves_out_openings_when_they_did_not_change(
    recruiter_client, frozen_now, body_openings
):
    job = _expired_job()

    _reopen(recruiter_client, job.id, {"deadline": "2026-06-20", **body_openings})

    [entry] = _audit("job.reopened")
    assert entry.details == {
        "status": {"from": "published", "to": "published"},
        "deadline": {"from": "2026-06-13", "to": "2026-06-20"},
    }


def test_reopening_a_job_that_is_still_open_answers_409(recruiter_client, frozen_now):
    job = make_published_job(EARLIER, deadline="2026-06-30")

    assert_error(_reopen(recruiter_client, job.id, {"deadline": "2026-07-30"}), 409, "conflict")
    job.refresh_from_db()
    assert job.deadline == date(2026, 6, 30)


def test_reopening_a_draft_answers_409(recruiter_client, frozen_now):
    job = make_job(deadline="2026-06-10")

    assert_error(_reopen(recruiter_client, job.id, {"deadline": "2026-06-20"}), 409, "conflict")


def test_reopening_an_open_job_with_a_bad_body_answers_409_before_422(recruiter_client, frozen_now):
    job = make_published_job(EARLIER, deadline="2026-06-30")

    assert_error(_reopen(recruiter_client, job.id, {"deadline": "not a date"}), 409, "conflict")


def test_reopening_an_unknown_job_answers_404_even_with_a_bad_body(recruiter_client, frozen_now):
    assert_error(_reopen(recruiter_client, 999999, {}), 404, "not_found")
    assert_error(_reopen(recruiter_client, 999999, {"deadline": "2026-06-20"}), 404, "not_found")


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({}, "deadline"),
        ({"deadline": "20 June"}, "deadline"),
        ({"deadline": "2026-06-20", "openings": "many"}, "openings"),
        ({"deadline": "2026-06-20", "openings": 0}, "openings"),
    ],
)
def test_reopen_with_a_missing_or_invalid_field_answers_422_naming_it(
    recruiter_client, frozen_now, body, field
):
    job = _expired_job()

    assert_error(_reopen(recruiter_client, job.id, body), 422, "validation_error", field)
    job.refresh_from_db()
    assert job.deadline == date(2026, 6, 13)


def test_reopen_without_a_session_answers_401(db, api_client):
    assert_error(_reopen(api_client, 1, {"deadline": "2026-06-20"}), 401, "not_authenticated")


def test_reopen_without_a_csrf_token_answers_403_csrf_failed(csrf_recruiter_client, frozen_now):
    job = _expired_job()

    response = _reopen(csrf_recruiter_client, job.id, {"deadline": "2026-06-20"})

    assert_error(response, 403, "csrf_failed")
    job.refresh_from_db()
    assert job.deadline == date(2026, 6, 13)


def test_reopen_with_a_valid_csrf_token_is_accepted(csrf_recruiter_client, frozen_now):
    job = _expired_job()
    token = _csrf_token(csrf_recruiter_client)

    response = _reopen(
        csrf_recruiter_client, job.id, {"deadline": "2026-06-20"}, HTTP_X_CSRFTOKEN=token
    )

    assert response.status_code == 200


def test_the_csrf_check_comes_before_not_found(csrf_recruiter_client, frozen_now):
    assert_error(_reopen(csrf_recruiter_client, 999999, {}), 403, "csrf_failed")


# --- close now (BR5.1) -------------------------------------------------------------------


def test_closing_a_published_job_sets_closed_and_records_job_closed(
    recruiter_client, recruiter, api_client, frozen_now
):
    job = make_published_job(EARLIER, title="Close me")

    response = _close(recruiter_client, job.id)

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "closed"
    job.refresh_from_db()
    assert job.status == "closed"
    assert job.updated_at == frozen_now
    [entry] = _audit("job.closed")
    assert (entry.actor, entry.target_id) == (recruiter, job.id)
    assert entry.created_at is not None
    assert entry.details == {"status": "closed"}
    assert api_client.get("/api/v1/public/jobs").json()["results"] == []
    public = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    assert public["closed_reason"] == "closed_by_recruiter"


@pytest.mark.parametrize("status", ["draft", "closed"])
def test_closing_a_draft_or_closed_job_answers_409_and_changes_nothing(
    recruiter_client, frozen_now, status
):
    job = make_job(status=status)

    assert_error(_close(recruiter_client, job.id), 409, "conflict")
    job.refresh_from_db()
    assert job.status == status
    assert _audit("job.closed") == []


def test_an_interviewer_closing_a_job_answers_403(interviewer_client, frozen_now):
    job = make_published_job(EARLIER)

    assert_error(_close(interviewer_client, job.id), 403, "forbidden")
    job.refresh_from_db()
    assert job.status == "published"


def test_closing_an_unknown_job_answers_404(recruiter_client, frozen_now):
    assert_error(_close(recruiter_client, 999999), 404, "not_found")


def test_closing_without_a_session_answers_401(db, api_client):
    assert_error(_close(api_client, 1), 401, "not_authenticated")


def test_closing_without_a_csrf_token_answers_403_csrf_failed(csrf_recruiter_client, frozen_now):
    job = make_published_job(EARLIER)

    assert_error(_close(csrf_recruiter_client, job.id), 403, "csrf_failed")
    job.refresh_from_db()
    assert job.status == "published"


def test_close_and_reopen_log_their_event_with_job_id_and_result(
    recruiter_client, caplog, frozen_now
):
    job = make_published_job(EARLIER)

    _close(recruiter_client, job.id)
    _close(recruiter_client, job.id)

    events = [(r.getMessage(), r.job_id, r.result) for r in caplog.records if r.name == "jobs.api"]
    assert events == [("job.closed", job.id, 200), ("job.closed", job.id, 409)]
