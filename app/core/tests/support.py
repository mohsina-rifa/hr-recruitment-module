"""Shared test data and checks: the fixed clock, the fixture password and the error body."""

import threading
from contextlib import contextmanager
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


@contextmanager
def job_row_locked(job_id):
    """Hold the job's row lock from another database connection until the block ends.

    Needs a `django_db(transaction=True)` test, so the other connection sees the job.
    """
    from jobs.models import Job

    with row_locked(Job, job_id):
        yield


@contextmanager
def row_locked(model, pk):
    """Hold one row's lock from another database connection until the block ends.

    Needs a `django_db(transaction=True)` test, so the other connection sees the row.
    """
    from django.db import connection, transaction

    locked = threading.Event()
    release = threading.Event()

    def hold():
        try:
            with transaction.atomic():
                model.objects.select_for_update().get(pk=pk)
                locked.set()
                release.wait(timeout=15)
        finally:
            connection.close()

    holder = threading.Thread(target=hold)
    holder.start()
    assert locked.wait(timeout=5)
    try:
        yield
    finally:
        release.set()
        holder.join()
