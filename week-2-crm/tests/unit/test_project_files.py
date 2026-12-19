"""Checks on committed project files: fake example values and Docker build context exclusions.

These read files only; no database and no network.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SECRET_KEYS = {
    "DJANGO_SECRET_KEY",
    "POSTGRES_PASSWORD",
    "SEED_MANAGER_PASSWORD",
    "SEED_SALESPERSON_PASSWORD",
}


def parse_env(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def test_env_example_has_fake_values():
    values = parse_env((ROOT / ".env.example").read_text(encoding="utf-8"))
    for key in SECRET_KEYS:
        assert "fake" in values[key].lower(), f"{key} must be a fake value"


def test_env_example_lists_every_setting_the_settings_read():
    values = parse_env((ROOT / ".env.example").read_text(encoding="utf-8"))
    for key in [
        "DJANGO_SECRET_KEY",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "DJANGO_ALLOWED_HOSTS",
        "SEED_MANAGER_PASSWORD",
        "SEED_SALESPERSON_PASSWORD",
        "SESSION_COOKIE_SECURE",
    ]:
        assert key in values


def test_dockerignore_excludes_git_and_env():
    lines = {
        line.strip() for line in (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
    }
    assert ".git" in lines
    assert ".env" in lines
