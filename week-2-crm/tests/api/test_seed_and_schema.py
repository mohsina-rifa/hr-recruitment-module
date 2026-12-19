"""Seed data and schema rules (BR1.12, R1.3)."""

import pytest
from django.core.management import call_command

from accounts.models import AppUser, Role

pytestmark = pytest.mark.django_db


@pytest.fixture
def seed_passwords(settings):
    settings.SEED_MANAGER_PASSWORD = "fake-manager-password"
    settings.SEED_SALESPERSON_PASSWORD = "fake-salesperson-password"
    return settings


def test_seed_data_is_present_on_first_start(seed_passwords):
    call_command("seed_users", verbosity=0)
    assert AppUser.objects.filter(role=Role.MANAGER).count() == 1
    assert AppUser.objects.filter(role=Role.SALESPERSON).count() >= 2


def test_seed_adds_nothing_on_second_run(seed_passwords):
    call_command("seed_users", verbosity=0)
    first = AppUser.objects.count()
    call_command("seed_users", verbosity=0)
    assert AppUser.objects.count() == first


def test_schema_is_created_or_updated_by_migrations_only():
    # Fails if the models and the migrations disagree; no change is made by hand.
    call_command("makemigrations", "accounts", "--check", "--dry-run", verbosity=0)
