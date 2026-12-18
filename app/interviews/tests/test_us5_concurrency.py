"""NFR7.13 and NFR7.14: interview writes and pipeline moves on the same applicant, with real
database connections in threads. Both take the application lock before the interview lock,
so they run one after the other and never deadlock."""

import threading
from contextlib import contextmanager

import pytest
from django.db import connection, transaction

from applications.tests.support import make_application, move_api, staff_csrf_client
from core.tests.support import FROZEN_NOW, assert_error, row_locked, send_together
from interviews.tests.support import (
    ELEVEN,
    TEN,
    audit_entries,
    cancel_api,
    dhaka,
    make_interview,
    reloaded,
    reschedule_api,
    schedule_api,
)
from jobs.tests.factories import make_published_job

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def booked(interviewer):
    application = make_application(
        make_published_job(FROZEN_NOW, deadline="2026-12-31"), "interview"
    )
    return make_interview(application, interviewer, TEN, ELEVEN)


@pytest.mark.parametrize("attempt", range(3))
def test_nfr7_14_a_move_and_a_reschedule_at_the_same_moment_both_finish_without_deadlock(
    recruiter, booked, attempt
):
    clients = [staff_csrf_client(recruiter), staff_csrf_client(recruiter)]
    application_id = booked.application_id

    move, reschedule = send_together(
        [
            lambda: move_api(clients[0], application_id, "screening", "Back to screening.", 1),
            lambda: reschedule_api(
                clients[1],
                booked.id,
                starts_at=dhaka(2026, 6, 16, 10),
                ends_at=dhaka(2026, 6, 16, 11),
            ),
        ]
    )

    # The move always wins its own lock; the reschedule either ran first or finds the
    # interview already cancelled. Neither hit a deadlock or a timeout.
    assert move.status_code == 200, move.content
    assert reschedule.status_code in (200, 409), reschedule.content
    if reschedule.status_code == 409:
        assert reschedule.json()["code"] == "conflict"
    assert reloaded(booked).status == "cancelled"
    assert len(audit_entries("interview.cancelled")) == 1


def test_nfr7_14_a_reschedule_waiting_over_5_seconds_for_the_application_answers_409_try_again(
    recruiter, booked
):
    from applications.models import Application

    client = staff_csrf_client(recruiter)

    with row_locked(Application, booked.application_id):
        response = reschedule_api(
            client, booked.id, starts_at=dhaka(2026, 6, 16, 10), ends_at=dhaka(2026, 6, 16, 11)
        )

    assert_error(response, 409, "try_again")
    assert reloaded(booked).starts_at == TEN
    assert audit_entries("interview.rescheduled") == []


def test_nfr7_14_a_cancel_waiting_over_5_seconds_for_the_application_answers_409_try_again(
    recruiter, booked
):
    from applications.models import Application

    client = staff_csrf_client(recruiter)

    # Proves cancel takes the application lock first, as reschedule does (C9).
    with row_locked(Application, booked.application_id):
        response = cancel_api(client, booked.id, "Interviewer is away.")

    assert_error(response, 409, "try_again")
    assert reloaded(booked).status == "scheduled"
    assert audit_entries("interview.cancelled") == []


@contextmanager
def _advisory_key_held(key):
    """Hold one interview advisory key from another connection until the block ends."""
    held, release = threading.Event(), threading.Event()

    def hold():
        try:
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", [key])
                held.set()
                release.wait(timeout=15)
        finally:
            connection.close()

    thread = threading.Thread(target=hold)
    thread.start()
    held.wait(timeout=5)
    try:
        yield
    finally:
        release.set()
        thread.join()


def test_nfr7_14_a_booking_waiting_over_5_seconds_for_an_interviewer_key_answers_409_try_again(
    recruiter, interviewer
):
    from interviews.models import Interview

    application = make_application(
        make_published_job(FROZEN_NOW, deadline="2026-12-31"), "interview"
    )
    client = staff_csrf_client(recruiter)

    with _advisory_key_held(f"interviewer:{interviewer.id}"):
        response = schedule_api(client, application.id, interviewer.id, TEN, ELEVEN)

    assert_error(response, 409, "try_again")
    assert Interview.objects.count() == 0
    assert audit_entries("interview.scheduled") == []
