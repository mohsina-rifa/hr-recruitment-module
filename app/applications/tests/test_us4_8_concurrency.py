"""US4.8 Simultaneous moves stay correct, with real database connections in threads."""

import threading

import pytest
from django.db import connection

from applications.tests.support import (
    assert_moved,
    assert_refused,
    event_count,
    make_application,
    move_api,
    reloaded,
    staff_csrf_client,
)
from core.tests.support import FROZEN_NOW, assert_error, row_locked
from jobs.tests.factories import make_published_job

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def screening(frozen_now):
    return make_application(make_published_job(FROZEN_NOW, deadline="2026-12-31"), "screening")


def _send_together(requests):
    """Send every request at the same moment, each from its own thread and connection."""
    start = threading.Barrier(len(requests))
    responses = [None] * len(requests)

    def send(index, request):
        try:
            start.wait(timeout=5)
            responses[index] = request()
        finally:
            connection.close()

    threads = [threading.Thread(target=send, args=item) for item in enumerate(requests)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return responses


def test_ac4_8_1_to_ac4_8_3_two_moves_with_the_same_version_at_once_give_one_clear_result(
    recruiter, screening
):
    clients = [staff_csrf_client(recruiter), staff_csrf_client(recruiter)]

    responses = _send_together(
        [
            lambda: move_api(clients[0], screening.id, "interview", version=1),
            lambda: move_api(clients[1], screening.id, "rejected", version=1),
        ]
    )

    # AC4.8.1: exactly one succeeds and the other answers 409.
    assert sorted(response.status_code for response in responses) == [200, 409]
    winner = next(response for response in responses if response.status_code == 200)
    stale = next(response for response in responses if response.status_code == 409)
    won_step = winner.json()["step"]
    # AC4.8.2: the stale answer gives the current step and its allowed moves.
    allowed = assert_refused(stale, won_step)
    assert allowed == (
        ["offer", "screening", "rejected", "withdrawn"]
        if won_step == "interview"
        else ["screening"]
    )
    # AC4.8.3: exactly one move is recorded.
    assert event_count(screening) == 1
    assert (reloaded(screening).step, reloaded(screening).version) == (won_step, 2)


def test_ac4_8_4_a_move_sent_with_an_older_version_answers_409_even_if_it_would_be_allowed(
    recruiter, screening
):
    client = staff_csrf_client(recruiter)
    assert_moved(move_api(client, screening.id, "interview", version=1), "interview", 2)

    # Back to Screening is allowed from Interview, but the request still holds version 1.
    allowed = assert_refused(move_api(client, screening.id, "screening", "Back.", 1), "interview")

    assert allowed == ["offer", "screening", "rejected", "withdrawn"]
    assert (reloaded(screening).step, event_count(screening)) == ("interview", 1)


def test_ac4_8_5_a_lock_held_longer_than_5_seconds_answers_409_try_again_and_changes_nothing(
    recruiter, screening
):
    from applications.models import Application
    from audit.models import AuditEntry

    client = staff_csrf_client(recruiter)

    with row_locked(Application, screening.pk):
        response = move_api(client, screening.id, "interview", version=1)

    assert_error(response, 409, "try_again")
    assert (reloaded(screening).step, reloaded(screening).version) == ("screening", 1)
    assert event_count(screening) == 0
    assert not AuditEntry.objects.filter(action="application.moved").exists()
