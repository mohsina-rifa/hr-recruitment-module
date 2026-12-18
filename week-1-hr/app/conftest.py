"""Shared pytest fixtures: invented staff users, API clients and a fixed clock."""

import pytest
from django.contrib.auth.hashers import make_password
from rest_framework.test import APIClient

from core.tests.support import FROZEN_NOW, TEST_PASSWORD


@pytest.fixture(scope="session")
def password_hash():
    # Hashing is deliberately slow; hash once and reuse it for fixture users.
    return make_password(TEST_PASSWORD)


def _make_user(email, full_name, role, password_hash):
    from accounts.models import User

    return User.objects.create(
        email=email, full_name=full_name, role=role, password=password_hash, is_active=True
    )


@pytest.fixture
def recruiter(db, password_hash):
    return _make_user("tanvir.test@acme.example", "Tanvir Test", "recruiter", password_hash)


@pytest.fixture
def interviewer(db, password_hash):
    return _make_user("farhana.test@acme.example", "ফারহানা টেস্ট", "interviewer", password_hash)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def recruiter_client(recruiter):
    client = APIClient()
    client.force_login(recruiter)
    return client


@pytest.fixture
def interviewer_client(interviewer):
    client = APIClient()
    client.force_login(interviewer)
    return client


@pytest.fixture
def sign_in():
    """Sign in through the real form flow: fetch the page for the CSRF cookie, then post."""

    def _sign_in(client, email, password):
        page = client.get("/login")
        token = page.cookies["csrftoken"].value
        return client.post(
            "/api/v1/auth/login",
            {"email": email, "password": password},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )

    return _sign_in


@pytest.fixture(autouse=True)
def cv_dir(settings, tmp_path):
    """Every test stores CVs in its own empty folder, never in build/private.

    Autouse for the whole suite, because the seed (run by tests in several areas)
    adds applications with CV files too.
    """
    settings.PRIVATE_MEDIA_ROOT = tmp_path / "private"
    return settings.PRIVATE_MEDIA_ROOT / "cvs"


@pytest.fixture
def frozen_now(monkeypatch):
    """Fix the app's one clock (core.time.now_utc) at 14 June 2026, Dhaka morning."""
    from core import time as clock

    monkeypatch.setattr(clock, "now_utc", lambda: FROZEN_NOW)
    return FROZEN_NOW
