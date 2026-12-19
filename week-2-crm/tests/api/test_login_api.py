"""API tests for login and logout: each endpoint once with good input and once with bad input."""

import logging

import pytest

from accounts.models import AppUser
from tests.api.conftest import MANAGER_EMAIL, PASSWORD, SALES_EMAIL, sign_in

pytestmark = pytest.mark.django_db


def test_signed_in_with_exactly_one_role(client, salesperson):
    response = sign_in(client, SALES_EMAIL)
    assert response.status_code == 200
    assert response.json()["role"] == "SALESPERSON"
    assert response.json()["full_name"] == "Fake Salesperson One"


def test_wrong_password_returns_401_and_stays_signed_out(client, salesperson):
    response = sign_in(client, SALES_EMAIL, password="wrong-password")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    # Still signed out: logout is refused with 401.
    assert client.post("/api/auth/logout").status_code == 401


def test_unknown_email_gets_the_same_401_message_as_a_wrong_password(client, salesperson):
    wrong_password = sign_in(client, SALES_EMAIL, password="wrong-password").json()
    unknown_email = sign_in(client, "nobody@example.test", password=PASSWORD).json()
    assert wrong_password == unknown_email


def test_no_credentials_on_a_protected_route_returns_401(client):
    response = client.post("/api/auth/logout")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_password_stored_as_hash(manager):
    stored = AppUser.objects.get(email=MANAGER_EMAIL)
    assert stored.password_hash != PASSWORD
    assert stored.check_password(PASSWORD)


def test_logs_hold_no_password_or_token(client, salesperson, caplog):
    caplog.set_level(logging.INFO)
    sign_in(client, SALES_EMAIL, password="Unique-Pass-9z")
    assert "Unique-Pass-9z" not in caplog.text
    assert "sessionid" not in caplog.text.lower()
    assert "csrftoken" not in caplog.text.lower()


def test_logs_hold_no_personal_data(client, salesperson, caplog):
    caplog.set_level(logging.INFO)
    sign_in(client, SALES_EMAIL, password="Unique-Pass-9z")
    assert SALES_EMAIL not in caplog.text
    assert "Fake Salesperson One" not in caplog.text


def test_one_good_input_per_endpoint_login(client, salesperson):
    response = sign_in(client, SALES_EMAIL)
    assert response.status_code == 200


def test_one_bad_input_per_endpoint_login(client, salesperson):
    response = client.post(
        "/api/auth/login", {"email": "not-an-email", "password": "x"}, format="json"
    )
    assert response.status_code == 422
    assert "email" in response.json()["error"]["fields"]


def test_one_good_input_per_endpoint_logout(client, salesperson):
    sign_in(client, SALES_EMAIL)
    assert client.post("/api/auth/logout").status_code == 204


def test_one_bad_input_per_endpoint_logout(client):
    assert client.post("/api/auth/logout").status_code == 401


def test_logout_without_csrf_token_is_refused(csrf_client, salesperson):
    sign_in(csrf_client, SALES_EMAIL)
    response = csrf_client.post("/api/auth/logout")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_missing_or_invalid_field_returns_422_naming_each_field(client, salesperson):
    response = client.post(
        "/api/auth/login",
        {"email": "not-an-email", "password": ["not", "text"]},
        format="json",
    )
    fields = response.json()["error"]["fields"]
    assert response.status_code == 422
    assert set(fields) == {"email", "password"}


def test_every_input_checked_on_server(client, salesperson):
    response = client.post("/api/auth/login", {"email": ["a@b.c"], "password": "x"}, format="json")
    assert response.status_code == 422
    assert "email" in response.json()["error"]["fields"]
    assert client.post("/api/auth/logout").status_code == 401


def test_unknown_fields_are_ignored(client, salesperson):
    response = client.post(
        "/api/auth/login",
        {"email": SALES_EMAIL, "password": PASSWORD, "role": "MANAGER"},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["role"] == "SALESPERSON"


def test_bad_json_body_returns_422(client):
    response = client.post("/api/auth/login", data="{not json", content_type="application/json")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


@pytest.mark.parametrize(
    "name",
    ["ফেইক বিক্রয়কর্মী তিন", "Mixed বাংলা Name"],
    ids=["bangla-only", "mixed-bangla-english"],
)
def test_bangla_and_english_text_matches_as_written(name):
    AppUser.objects.create(
        email=f"{abs(hash(name))}@example.test",
        role="SALESPERSON",
        full_name=name,
        password_hash="x",
    )
    stored = AppUser.objects.get(full_name=name)
    assert stored.full_name == name
