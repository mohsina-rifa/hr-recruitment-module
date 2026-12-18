"""Proves the test runner starts Django with the project settings (AC1.1.4)."""

from django.conf import settings


def test_runner_loads_project_settings_with_custom_user_model():
    assert settings.AUTH_USER_MODEL == "accounts.User"
    assert settings.REST_FRAMEWORK["EXCEPTION_HANDLER"] == "core.errors.exception_handler"
