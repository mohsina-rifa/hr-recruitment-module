import pytest
from django.db.backends.postgresql.operations import DatabaseOperations
from rest_framework.test import APIClient

from accounts.models import AppUser, Role

MANAGER_EMAIL = "manager@example.test"
SALES_EMAIL = "sales1@example.test"
OTHER_SALES_EMAIL = "sales2@example.test"
PASSWORD = "test-password-123"


@pytest.fixture(autouse=True, scope="session")
def _flush_past_history_guard():
    """Let Django's flush clean up after the transactional tests (test-only; the app never flushes).

    A transactional test ends with Django's flush, which TRUNCATEs every table. The statement guard
    on the history table refuses TRUNCATE (BR5.11), so the flush would fail. This wraps the flush
    so the one guard is switched off inside the flush's own transaction and switched back on
    before that transaction commits. The guard stays in force for every other statement.
    """
    original = DatabaseOperations.sql_flush

    def sql_flush(self, style, tables, *args, **kwargs):
        statements = original(self, style, tables, *args, **kwargs)
        if "history_leadevent" not in tables:
            return statements
        return [
            "ALTER TABLE history_leadevent DISABLE TRIGGER lead_event_no_truncate",
            *statements,
            "ALTER TABLE history_leadevent ENABLE TRIGGER lead_event_no_truncate",
        ]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(DatabaseOperations, "sql_flush", sql_flush)
        yield


def create_user(email, role, full_name, password=PASSWORD):
    user = AppUser(email=email, role=role, full_name=full_name)
    user.set_password(password)
    user.save()
    return user


@pytest.fixture
def manager(db):
    return create_user(MANAGER_EMAIL, Role.MANAGER, "Fake Manager")


@pytest.fixture
def salesperson(db):
    return create_user(SALES_EMAIL, Role.SALESPERSON, "Fake Salesperson One")


@pytest.fixture
def other_salesperson(db):
    return create_user(OTHER_SALES_EMAIL, Role.SALESPERSON, "Fake Salesperson Two")


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def csrf_client():
    """Client that enforces CSRF, to check the token rule for signed-in requests."""
    return APIClient(enforce_csrf_checks=True)


def sign_in(client, email, password=PASSWORD):
    return client.post(
        "/api/auth/login",
        {"email": email, "password": password},
        format="json",
    )
