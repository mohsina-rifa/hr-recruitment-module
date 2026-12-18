"""Fixtures for the apply tests: an open job and a client that sends a real CSRF token."""

import pytest
from rest_framework.test import APIClient

from applications.tests.support import staff_csrf_client
from core.tests.support import FROZEN_NOW
from jobs.tests.factories import make_published_job


@pytest.fixture
def open_job(db, frozen_now):
    """Open on FROZEN_NOW, with the salary and type AC3.1.2 names."""
    return make_published_job(
        FROZEN_NOW,
        title="Backend Developer",
        salary_min=40000,
        salary_max=60000,
        employment_type="permanent",
        deadline="2026-12-31",
    )


@pytest.fixture
def recruiter_csrf(recruiter):
    return staff_csrf_client(recruiter)


@pytest.fixture
def interviewer_csrf(interviewer):
    return staff_csrf_client(interviewer)


@pytest.fixture
def csrf_client(db):
    """An anonymous client that is refused without a token, holding the cookie a page sets."""
    client = APIClient(enforce_csrf_checks=True)
    client.get("/login")
    return client
