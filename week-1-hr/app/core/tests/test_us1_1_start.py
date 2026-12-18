"""US1.1 Start and try the system with one command."""

import re
from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings
from django.core.management import CommandError, call_command
from django.db import OperationalError

from core.tests.support import assert_error

BENGALI = re.compile("[ঀ-৿]")
SEED_PASSWORD = "Invented-Seed-Pass-1"


@pytest.fixture
def seed_enabled(settings):
    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = SEED_PASSWORD


def _counts():
    from accounts.models import User
    from audit.models import AuditEntry
    from jobs.models import Job

    return User.objects.count(), Job.objects.count(), AuditEntry.objects.count()


def test_ac1_1_6_health_answers_200_when_database_running(db, api_client):
    response = api_client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ac1_1_7_health_answers_503_with_error_body_when_database_down(api_client):
    failure = OperationalError("could not connect to server at 10.1.2.3")
    with mock.patch("core.api.database_answers", side_effect=failure):
        response = api_client.get("/api/v1/health")

    body = assert_error(response, 503, "unavailable")
    assert set(body) == {"status", "code", "message", "request_id"}
    assert "10.1.2.3" not in response.content.decode()


def test_ac1_1_5_openapi_matches_committed_file():
    from drf_spectacular.generators import SchemaGenerator
    from drf_spectacular.renderers import OpenApiYamlRenderer

    schema = SchemaGenerator().get_schema(request=None, public=True)
    generated = OpenApiYamlRenderer().render(schema, renderer_context={}).decode()
    committed = (Path(settings.REPO_DIR) / "openapi.yaml").read_text(encoding="utf-8")

    assert generated == committed, "openapi.yaml differs from the code: run `make openapi`"


def _repo_file(name):
    return (Path(settings.REPO_DIR) / name).read_text(encoding="utf-8")


def _env_example():
    lines = _repo_file(".env.example").splitlines()
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


def test_ac1_1_4_make_test_runs_every_suite_with_its_coverage_floor_and_report():
    makefile = _repo_file("Makefile")
    pyproject = _repo_file("pyproject.toml")
    vitest = _repo_file("web/vitest.config.js")
    playwright = _repo_file("e2e/playwright.config.ts")

    assert re.search(r"^test: db test-api test-web test-e2e$", makefile, re.MULTILINE)
    assert "--cov-fail-under=80" in pyproject
    assert "npm --prefix web run test -- --coverage" in makefile
    assert re.search(r"thresholds:\s*\{\s*lines:\s*65", vitest)
    assert '"html"' in playwright


def test_ac1_1_8_readme_explains_start_tests_and_seed_sign_ins_with_no_real_secrets():
    from accounts.seed import SEED_USERS

    readme = _repo_file("README.md")
    env = _env_example()

    for step in ("cp .env.example .env", "docker compose up", "make install", "make test"):
        assert step in readme, step
    for email, _name, _role in SEED_USERS:
        assert email in readme, email
    assert env["SEED_USER_PASSWORD"] in readme
    assert env["DJANGO_SECRET_KEY"] not in readme
    assert env["POSTGRES_PASSWORD"] not in readme


def test_ac1_1_2_interim_seed_creates_recruiter_two_interviewers_and_bangla_published_job(
    db, seed_enabled
):
    from accounts.models import User
    from jobs.models import Job

    call_command("seed")

    assert User.objects.filter(role="recruiter").count() == 1
    assert User.objects.filter(role="interviewer").count() == 2
    published = list(Job.objects.filter(status="published"))
    assert len(published) >= 2
    assert any(BENGALI.search(job.title) for job in published)
    assert all(job.published_at is not None for job in published)


def test_ac1_1_3_seed_adds_nothing_again_and_keeps_recruiter_edit(db, seed_enabled, api_client):
    from accounts.models import User
    from jobs.models import Job

    call_command("seed")
    job = Job.objects.order_by("id").first()
    api_client.force_login(User.objects.get(role="recruiter"))
    edited = api_client.patch(
        f"/api/v1/jobs/{job.id}", {"title": "Edited by the recruiter"}, format="json"
    )
    assert edited.status_code == 200
    before = _counts()

    call_command("seed")

    assert _counts() == before
    job.refresh_from_db()
    assert job.title == "Edited by the recruiter"


def test_seed_does_nothing_when_seed_on_start_is_false(db, settings):
    settings.SEED_ON_START = False
    settings.SEED_USER_PASSWORD = SEED_PASSWORD

    call_command("seed")

    assert _counts() == (0, 0, 0)


def test_seed_refuses_to_run_without_a_seed_user_password(db, settings):
    settings.SEED_ON_START = True
    settings.SEED_USER_PASSWORD = ""

    with pytest.raises(CommandError, match="SEED_USER_PASSWORD"):
        call_command("seed")
    assert _counts() == (0, 0, 0)


def test_seed_keeps_an_existing_user_with_a_seed_email_unchanged(db, seed_enabled, recruiter):
    from accounts.models import User

    User.objects.create(
        email="tanvir@acme.example", full_name="Changed Name", role="recruiter", password="x"
    )

    call_command("seed")

    kept = User.objects.get(email="tanvir@acme.example")
    assert kept.full_name == "Changed Name"
    assert kept.password == "x"


def test_ac1_1_1_interim_migrations_are_applied_and_health_answers_on_start(db, api_client):
    # Interim for AC1.1.1: the job list page at / is built and tested in u2-public-jobs.
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor

    executor = MigrationExecutor(connection)
    pending = executor.migration_plan(executor.loader.graph.leaf_nodes())

    assert pending == []
    assert api_client.get("/api/v1/health").status_code == 200
