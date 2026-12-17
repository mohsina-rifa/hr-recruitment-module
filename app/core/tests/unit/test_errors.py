"""Every row of the SRS error mapping table (BR3.4, NFR1). No database."""

import pytest
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.db import IntegrityError, OperationalError
from django.http import Http404
from rest_framework import exceptions as drf

from core.errors import (
    Conflict,
    CsrfFailed,
    Invalid,
    NotFound,
    TryAgain,
    Unavailable,
    csrf_failure,
    exception_handler,
    is_lock_failure,
)
from core.logging import REQUEST_ID
from core.tests.support import db_error


@pytest.fixture(autouse=True)
def request_id():
    token = REQUEST_ID.set("req-123")
    yield "req-123"
    REQUEST_ID.reset(token)


def handle(exc):
    return exception_handler(exc, {"request": None})


def test_drf_validation_error_answers_422_naming_each_field():
    response = handle(drf.ValidationError({"title": ["Too long."], "openings": ["Too small."]}))

    assert response.status_code == 422
    assert response.data["code"] == "validation_error"
    assert response.data["fields"] == {"title": ["Too long."], "openings": ["Too small."]}
    assert response.data["request_id"] == "req-123"


def test_validation_error_without_field_names_uses_non_field_errors():
    response = handle(drf.ValidationError(["Not allowed together."]))

    assert response.data["fields"] == {"non_field_errors": ["Not allowed together."]}


def test_invalid_from_a_service_answers_422_naming_its_field():
    response = handle(Invalid("deadline", "The deadline has passed."))

    assert response.status_code == 422
    assert response.data["fields"] == {"deadline": ["The deadline has passed."]}


def test_not_authenticated_answers_401_with_the_session_challenge():
    response = handle(drf.NotAuthenticated())

    assert response.status_code == 401
    assert response.data["code"] == "not_authenticated"
    assert response["WWW-Authenticate"] == "Session"


def test_authentication_failed_answers_401_with_its_own_message():
    response = handle(drf.AuthenticationFailed("The email or password is not correct."))

    assert response.status_code == 401
    assert response.data["message"] == "The email or password is not correct."


@pytest.mark.parametrize("exc", [drf.PermissionDenied(), DjangoPermissionDenied()])
def test_wrong_role_answers_403_forbidden(exc):
    response = handle(exc)

    assert (response.status_code, response.data["code"]) == (403, "forbidden")


def test_failed_csrf_check_answers_403_csrf_failed():
    response = handle(CsrfFailed())

    assert (response.status_code, response.data["code"]) == (403, "csrf_failed")


def test_csrf_failure_view_answers_the_same_403_body():
    response = csrf_failure(None, reason="CSRF cookie not set.")

    assert response.status_code == 403
    assert b'"code": "csrf_failed"' in response.content
    assert b"CSRF cookie not set" not in response.content


@pytest.mark.parametrize("exc", [Http404(), drf.NotFound(), NotFound()])
def test_not_found_answers_404(exc):
    response = handle(exc)

    assert (response.status_code, response.data["code"]) == (404, "not_found")


def test_conflict_answers_409_with_its_extra_members():
    response = handle(Conflict("Not allowed now.", current_step="offer", allowed_moves=["hired"]))

    assert response.status_code == 409
    assert response.data["code"] == "conflict"
    assert response.data["current_step"] == "offer"
    assert response.data["allowed_moves"] == ["hired"]


@pytest.mark.parametrize(
    ("constraint", "code"),
    [
        ("one_application_per_person", "duplicate_application"),
        ("no_interviewer_clash", "interviewer_clash"),
        ("no_applicant_clash", "applicant_clash"),
        ("one_open_offer", "open_offer_exists"),
    ],
)
def test_integrity_error_on_a_named_constraint_answers_409_with_its_code(constraint, code):
    response = handle(db_error(IntegrityError, "23505", constraint))

    assert (response.status_code, response.data["code"]) == (409, code)


def test_check_violation_on_an_input_field_answers_422_naming_the_field():
    response = handle(db_error(IntegrityError, "23514", "job_salary_order"))

    assert response.status_code == 422
    assert "salary_min" in response.data["fields"]


def test_check_violation_on_another_constraint_answers_422_with_non_field_errors():
    response = handle(db_error(IntegrityError, "23514", "some_other_check"))

    assert "non_field_errors" in response.data["fields"]


def test_integrity_error_on_any_other_constraint_answers_500():
    response = handle(db_error(IntegrityError, "23503", "some_foreign_key"))

    assert (response.status_code, response.data["code"]) == (500, "server_error")


@pytest.mark.parametrize("sqlstate", ["40P01", "55P03"])
def test_deadlock_or_lock_timeout_answers_409_try_again(sqlstate):
    error = db_error(OperationalError, sqlstate)
    response = handle(error)

    assert is_lock_failure(error)
    assert (response.status_code, response.data["code"]) == (409, "try_again")


def test_other_database_errors_answer_500():
    error = db_error(OperationalError, "08006")

    assert not is_lock_failure(error)
    assert handle(error).status_code == 500


def test_try_again_from_a_service_answers_409_try_again():
    assert handle(TryAgain()).data["code"] == "try_again"


def test_malformed_body_answers_422_with_non_field_errors():
    response = handle(drf.ParseError("JSON parse error - Expecting value"))

    assert response.status_code == 422
    assert "non_field_errors" in response.data["fields"]
    assert "Expecting value" not in str(response.data)


def test_method_not_allowed_answers_405():
    response = handle(drf.MethodNotAllowed("DELETE"))

    assert (response.status_code, response.data["code"]) == (405, "method_not_allowed")


def test_unsupported_media_type_answers_415():
    response = handle(drf.UnsupportedMediaType("text/plain"))

    assert (response.status_code, response.data["code"]) == (415, "unsupported_media_type")


def test_database_unreachable_answers_503_unavailable():
    response = handle(Unavailable())

    assert (response.status_code, response.data["code"]) == (503, "unavailable")


def test_another_drf_error_keeps_its_status_and_code():
    response = handle(drf.Throttled())

    assert (response.status_code, response.data["code"]) == (429, "throttled")


def test_anything_else_answers_500_with_a_generic_message_and_no_details(caplog):
    response = handle(RuntimeError("password=hunter2 in a stack frame"))

    assert response.status_code == 500
    assert response.data == {
        "status": 500,
        "code": "server_error",
        "message": "Something went wrong on our side. Please try again later.",
        "request_id": "req-123",
    }
    assert [record.getMessage() for record in caplog.records] == ["server_error"]
