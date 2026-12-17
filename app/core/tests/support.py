"""Shared test data and checks: the fixed clock, the fixture password and the error body."""

from datetime import UTC, datetime
from types import SimpleNamespace

# Sunday 14 June 2026, 10:00 in Dhaka (UTC+6): the "today" used in the stories.
FROZEN_NOW = datetime(2026, 6, 14, 4, 0, tzinfo=UTC)
TEST_PASSWORD = "Invented-Test-Pass-1"


def assert_error(response, status, code, field=None):
    """Assert the shared error body and return it as a dict."""
    assert response.status_code == status, response.content
    body = response.json()
    assert body["status"] == status
    assert body["code"] == code
    assert body["message"]
    assert body["request_id"] == response["X-Request-ID"]
    if field is not None:
        assert field in body["fields"], body
    return body


class FakeDriverError(Exception):
    """Stands in for the psycopg error Django wraps: it carries sqlstate and diag."""

    def __init__(self, sqlstate, constraint):
        super().__init__("database said no")
        self.sqlstate = sqlstate
        self.diag = SimpleNamespace(constraint_name=constraint)


def db_error(error_class, sqlstate, constraint=None):
    """A Django database error carrying a PostgreSQL state, as psycopg would cause it."""
    error = error_class("database said no")
    error.__cause__ = FakeDriverError(sqlstate, constraint)
    return error
