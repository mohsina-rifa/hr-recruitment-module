import pytest
from rest_framework.test import APIClient

from accounts.models import AppUser, Role

MANAGER_EMAIL = "manager@example.test"
SALES_EMAIL = "sales1@example.test"
OTHER_SALES_EMAIL = "sales2@example.test"
PASSWORD = "test-password-123"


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
