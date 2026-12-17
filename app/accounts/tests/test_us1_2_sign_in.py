"""US1.2 Sign in and sign out."""

import logging

import pytest
from rest_framework.test import APIClient

from core.tests.support import TEST_PASSWORD, assert_error

GENERAL_MESSAGE = "The email or password is not correct."


@pytest.fixture
def csrf_client():
    # A client that checks CSRF exactly as a browser session would.
    return APIClient(enforce_csrf_checks=True)


def _without_request_id(body):
    return {key: value for key, value in body.items() if key != "request_id"}


def test_ac1_2_1_recruiter_signs_in_and_is_taken_to_recruiter_screen(
    recruiter, csrf_client, sign_in
):
    response = sign_in(csrf_client, recruiter.email, TEST_PASSWORD)

    assert response.status_code == 200
    assert response.json() == {
        "id": recruiter.id,
        "full_name": recruiter.full_name,
        "role": "recruiter",
        "redirect": "/recruiter/",
    }
    assert csrf_client.get("/recruiter/").status_code == 200


def test_ac1_2_2_interviewer_signs_in_and_is_taken_to_my_interviews(
    interviewer, csrf_client, sign_in
):
    response = sign_in(csrf_client, interviewer.email, TEST_PASSWORD)

    assert response.status_code == 200
    assert response.json()["redirect"] == "/my/interviews"
    assert csrf_client.get("/my/interviews").status_code == 200


def test_ac1_2_3_wrong_password_answers_401_with_general_message(recruiter, csrf_client, sign_in):
    response = sign_in(csrf_client, recruiter.email, "not-the-password")

    body = assert_error(response, 401, "not_authenticated")
    assert body["message"] == GENERAL_MESSAGE


def test_ac1_2_4_unknown_email_answers_401_with_same_message_as_wrong_password(
    recruiter, csrf_client, sign_in
):
    wrong_password = sign_in(csrf_client, recruiter.email, "not-the-password")
    unknown_email = sign_in(csrf_client, "nobody@acme.example", TEST_PASSWORD)

    assert_error(unknown_email, 401, "not_authenticated")
    assert _without_request_id(unknown_email.json()) == _without_request_id(wrong_password.json())


def test_ac1_2_5_sign_in_without_csrf_token_answers_403_and_creates_no_session(
    recruiter, csrf_client
):
    response = csrf_client.post(
        "/api/v1/auth/login",
        {"email": recruiter.email, "password": TEST_PASSWORD},
        format="json",
    )

    assert_error(response, 403, "csrf_failed")
    assert "sessionid" not in response.cookies
    assert_error(csrf_client.get("/api/v1/auth/me"), 401, "not_authenticated")


def test_ac1_2_6_sign_out_answers_204_and_a_later_staff_call_answers_401(
    recruiter, csrf_client, sign_in
):
    sign_in(csrf_client, recruiter.email, TEST_PASSWORD)
    assert csrf_client.get("/api/v1/auth/me").status_code == 200
    # Signing in rotates the CSRF token; the browser reads the new one from the cookie.
    token = csrf_client.cookies["csrftoken"].value

    response = csrf_client.post("/api/v1/auth/logout", HTTP_X_CSRFTOKEN=token)

    assert response.status_code == 204
    assert_error(csrf_client.get("/api/v1/jobs"), 401, "not_authenticated")


def test_ac1_2_7_logs_hold_no_password_email_or_name(recruiter, csrf_client, sign_in, caplog):
    caplog.set_level(logging.DEBUG)

    sign_in(csrf_client, recruiter.email, "Wrong-Secret-Pass-9")
    sign_in(csrf_client, recruiter.email, TEST_PASSWORD)

    messages = [record.getMessage() for record in caplog.records]
    assert "auth.login_failed" in messages
    assert "auth.login_succeeded" in messages
    for record in caplog.records:
        logged = record.getMessage() + repr(vars(record))
        for secret in (recruiter.email, recruiter.full_name, TEST_PASSWORD, "Wrong-Secret-Pass-9"):
            assert secret not in logged


def test_ac1_2_8_stored_password_is_a_slow_adaptive_hash(db):
    from accounts.models import User

    user = User.objects.create_user(
        email="hash.check@acme.example",
        password="Plain-Pass-Example-1",
        full_name="Hash Check",
        role="recruiter",
    )

    stored = User.objects.values_list("password", flat=True).get(pk=user.pk)
    assert stored.startswith("pbkdf2_sha256$")
    assert "Plain-Pass-Example-1" not in stored


def test_sign_in_trims_and_lower_cases_the_email(recruiter, csrf_client, sign_in):
    response = sign_in(csrf_client, "  TANVIR.Test@ACME.example ", TEST_PASSWORD)

    assert response.status_code == 200
    assert response.json()["id"] == recruiter.id


def test_sign_in_of_an_inactive_user_answers_401_with_the_general_message(
    recruiter, csrf_client, sign_in
):
    recruiter.is_active = False
    recruiter.save()

    response = sign_in(csrf_client, recruiter.email, TEST_PASSWORD)

    assert assert_error(response, 401, "not_authenticated")["message"] == GENERAL_MESSAGE


def test_sign_in_with_missing_fields_answers_422_naming_each_field(db, csrf_client, sign_in):
    response = sign_in(csrf_client, "", "")

    body = assert_error(response, 422, "validation_error")
    assert set(body["fields"]) == {"email", "password"}


def test_created_user_email_is_stored_lower_cased(db):
    from accounts.models import User

    user = User.objects.create_user(
        email="  Mixed.Case@Acme.Example ", password="x-pass-1", full_name="M", role="recruiter"
    )

    assert user.email == "mixed.case@acme.example"


def test_me_answers_the_signed_in_users_id_name_and_role(recruiter_client, recruiter):
    response = recruiter_client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json() == {
        "id": recruiter.id,
        "full_name": recruiter.full_name,
        "role": "recruiter",
    }


def test_signed_in_visitor_opening_the_sign_in_page_goes_to_their_screen(interviewer_client):
    response = interviewer_client.get("/login")

    assert response.status_code == 302
    assert response["Location"] == "/my/interviews"
