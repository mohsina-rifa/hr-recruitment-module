"""Fixtures for the interview tests: staff clients that must send a CSRF token, a second
interviewer, an applicant at Interview made with U4's helper, and a settable clock."""

from unittest import mock

import pytest
from django.core.management import call_command

from applications.tests.support import make_application, staff_csrf_client
from core.tests.support import FROZEN_NOW
from interviews.tests.support import SECOND_INTERVIEWER_EMAIL, THURSDAY_NOON
from jobs.tests.factories import make_published_job


@pytest.fixture
def second_interviewer(db, password_hash):
    from accounts.models import User

    return User.objects.create(
        email=SECOND_INTERVIEWER_EMAIL,
        full_name="Rakib Test",
        role="interviewer",
        password=password_hash,
        is_active=True,
    )


@pytest.fixture
def recruiter_csrf(recruiter):
    return staff_csrf_client(recruiter)


@pytest.fixture
def interviewer_csrf(interviewer):
    return staff_csrf_client(interviewer)


@pytest.fixture
def second_interviewer_csrf(second_interviewer):
    return staff_csrf_client(second_interviewer)


@pytest.fixture
def open_job(db, frozen_now):
    return make_published_job(FROZEN_NOW, title="Backend Developer", deadline="2026-12-31")


@pytest.fixture
def at_interview(open_job):
    """An applicant at step Interview, stored with U4's helper."""
    return make_application(open_job, "interview", full_name="নুসরাত জাহান")


@pytest.fixture
def clock(monkeypatch, frozen_now):
    """Set the app's one clock to any instant: clock(dhaka(2026, 6, 15, 10, 59))."""
    from core import time as app_time

    def set_now(instant):
        monkeypatch.setattr(app_time, "now_utc", lambda: instant)
        return instant

    return set_now


@pytest.fixture
def seed(settings, cv_dir, monkeypatch):
    """Run the seed command at THURSDAY_NOON: seed() answers the message it wrote."""
    from core import time as app_time

    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = "Invented-Seed-Pass-1"
    monkeypatch.setattr(app_time, "now_utc", lambda: THURSDAY_NOON)

    def run() -> str:
        out = mock.MagicMock()
        call_command("seed", stdout=out)
        return "".join(call.args[0] for call in out.write.call_args_list)

    return run
