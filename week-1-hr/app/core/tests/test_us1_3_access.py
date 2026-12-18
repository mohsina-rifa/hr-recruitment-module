"""US1.3 Role and scope checks on every staff action."""

import pytest

from core.tests.support import assert_error

STAFF_ENDPOINTS = [
    ("GET", "/api/v1/auth/me"),
    ("POST", "/api/v1/auth/logout"),
    ("GET", "/api/v1/jobs"),
    ("POST", "/api/v1/jobs"),
    ("GET", "/api/v1/jobs/1"),
    ("PATCH", "/api/v1/jobs/1"),
    ("POST", "/api/v1/jobs/1/publish"),
]
VALID_JOB = {
    "title": "Data Analyst",
    "description": "Builds the monthly hiring reports.",
    "department": "Analytics",
    "location": "Dhaka",
    "employment_type": "permanent",
    "salary_min": 50000,
    "salary_max": 70000,
    "openings": 1,
    "deadline": "2026-12-31",
}


@pytest.mark.parametrize(("method", "path"), STAFF_ENDPOINTS)
def test_ac1_3_1_staff_api_call_without_session_answers_401_with_error_body(
    db, api_client, method, path
):
    response = api_client.generic(method, path, "{}", content_type="application/json")

    assert_error(response, 401, "not_authenticated")
    assert response["WWW-Authenticate"] == "Session"


@pytest.mark.parametrize("path", ["/recruiter/", "/my/interviews"])
def test_ac1_3_2_signed_out_visitor_opening_a_staff_page_is_sent_to_sign_in(client, path):
    response = client.get(path)

    assert response.status_code == 302
    assert response["Location"] == f"/login?next={path}"


def test_ac1_3_3_interviewer_calling_a_recruiter_only_endpoint_answers_403(interviewer_client):
    from jobs.models import Job

    response = interviewer_client.post("/api/v1/jobs", VALID_JOB, format="json")

    assert_error(response, 403, "forbidden")
    assert Job.objects.count() == 0


@pytest.mark.urls("core.tests.urls")
def test_ac1_3_4_recruiter_calling_an_interviewer_only_endpoint_answers_403(
    recruiter_client, interviewer_client
):
    assert_error(recruiter_client.get("/api/v1/test/interviewer-only"), 403, "forbidden")
    assert interviewer_client.get("/api/v1/test/interviewer-only").status_code == 200


@pytest.mark.urls("core.tests.urls")
def test_ac1_3_5_unexpected_error_answers_500_with_request_id_and_no_stack_trace(
    recruiter_client, caplog
):
    response = recruiter_client.get("/api/v1/test/failing")

    body = assert_error(response, 500, "server_error")
    assert set(body) == {"status", "code", "message", "request_id"}
    text = response.content.decode()
    for leak in ("Traceback", "RuntimeError", "internal detail"):
        assert leak not in text
    logged = [record for record in caplog.records if record.getMessage() == "server_error"]
    assert len(logged) == 1
    assert logged[0].levelname == "ERROR"
    assert logged[0].error_type == "RuntimeError"


def test_interviewer_opening_the_recruiter_screen_answers_403(interviewer_client):
    assert interviewer_client.get("/recruiter/").status_code == 403


def test_recruiter_opening_my_interviews_answers_403(recruiter_client):
    assert recruiter_client.get("/my/interviews").status_code == 403


def test_answers_carry_the_security_headers(db, api_client):
    for response in (api_client.get("/login"), api_client.get("/api/v1/health")):
        assert response["X-Content-Type-Options"] == "nosniff"
        assert response["X-Frame-Options"] == "DENY"
        assert response["Referrer-Policy"] == "same-origin"
        policy = response["Content-Security-Policy"]
        assert "script-src 'self'" in policy
        assert "unsafe-inline" not in policy
        assert "unsafe-eval" not in policy
        assert len(response["X-Request-ID"]) == 32
