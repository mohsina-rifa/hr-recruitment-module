"""Role and ownership rules over HTTP, using the test-only probe routes in tests/api/urls.py."""

import pytest

from tests.api.conftest import SALES_EMAIL, sign_in

pytestmark = [pytest.mark.django_db, pytest.mark.urls("tests.api.urls")]


def test_another_salesperson_record_returns_404(client, salesperson, other_salesperson):
    sign_in(client, SALES_EMAIL)
    response = client.get(f"/api/_probe/owned/{other_salesperson.pk}")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_own_record_is_visible_to_its_salesperson(client, salesperson):
    sign_in(client, SALES_EMAIL)
    assert client.get(f"/api/_probe/owned/{salesperson.pk}").status_code == 200


def test_manager_returns_any_record(client, manager, salesperson):
    from tests.api.conftest import MANAGER_EMAIL, PASSWORD

    sign_in(client, MANAGER_EMAIL, PASSWORD)
    assert client.get(f"/api/_probe/owned/{salesperson.pk}").status_code == 200


def test_salesperson_calling_manager_only_action_returns_403(client, salesperson):
    sign_in(client, SALES_EMAIL)
    response = client.get("/api/_probe/manager-only")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_manager_calling_salesperson_only_action_returns_403(client, manager):
    from tests.api.conftest import MANAGER_EMAIL, PASSWORD

    sign_in(client, MANAGER_EMAIL, PASSWORD)
    assert client.get("/api/_probe/salesperson-only").status_code == 403


def test_protected_probe_without_session_returns_401(client, salesperson):
    assert client.get(f"/api/_probe/owned/{salesperson.pk}").status_code == 401


def test_conflicting_request_returns_409_with_message(client, salesperson):
    sign_in(client, SALES_EMAIL)
    response = client.get("/api/_probe/conflict")
    assert response.status_code == 409
    assert response.json()["error"]["message"] == "A follow-up already exists at this time."
    assert response.json()["error"]["conflicts"] == []


def test_unexpected_error_returns_no_stack_trace(client):
    response = client.get("/api/_probe/crash")
    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "server_error"
    assert "internal-secret-detail" not in response.content.decode()
    assert "Traceback" not in response.content.decode()
