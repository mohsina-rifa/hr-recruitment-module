"""ApplyService beyond the API scenarios: the snapshot, the CV cleanup on every failure path,
the log line, the upload handling of a large CV and the committed migration."""

import json
import logging
from contextlib import contextmanager
from unittest import mock

import pytest
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.core.management import call_command
from django.db import OperationalError

from applications import services
from applications.services import ApplyService
from applications.tests.support import (
    FIVE_MIB,
    NUSRAT,
    apply_api,
    fixture_bytes,
    padded_pdf,
    stored_cvs,
    upload,
)
from core.errors import Conflict, TryAgain
from core.logging import JsonFormatter, PersonalDataFilter, RequestIdFilter
from core.tests.support import FROZEN_NOW
from jobs.tests.factories import make_job

BANGLA_NAME = "নুসরাত জাহান"
CV_NAME = "nusrat-private-cv.pdf"


def _apply(job, **overrides):
    fields = {"full_name": BANGLA_NAME, "email": NUSRAT, "cv_file": upload(CV_NAME)}
    fields.update(overrides)
    return ApplyService.apply(
        job.id, fields["full_name"], fields["email"], fields["cv_file"], FROZEN_NOW
    )


def test_ac3_1_2_and_ac3_1_3_the_snapshot_is_copied_and_never_follows_a_job_edit(open_job):
    from jobs import services as job_services

    application = _apply(open_job)
    job_services.edit_job(
        job_id=open_job.id,
        changes={"salary_min": 10, "salary_max": 20, "employment_type": "contract"},
        now=FROZEN_NOW,
    )

    application.refresh_from_db()
    snapshot = (
        application.snapshot_salary_min,
        application.snapshot_salary_max,
        application.snapshot_employment_type,
    )
    assert snapshot == (40000, 60000, "permanent")


def test_the_application_keeps_the_typed_email_and_its_normalised_key(open_job):
    application = _apply(open_job, email="  Nusrat@Example.COM ")

    assert application.email == "Nusrat@Example.COM"
    assert application.email_key == "nusrat@example.com"
    assert application.cv_original_name == CV_NAME
    assert (application.rejected_from, application.version) == ("", 1)


def test_br3_3_the_cv_is_deleted_when_the_job_is_closed_at_apply(db, frozen_now, cv_dir):
    closed = make_job(status="closed", published_at=frozen_now)

    with pytest.raises(Conflict):
        _apply(closed)

    assert stored_cvs(cv_dir) == []


def test_br3_3_the_cv_is_deleted_when_the_database_fails_during_the_insert(open_job, cv_dir):
    from applications.models import Application

    with (
        mock.patch.object(Application.objects, "create", side_effect=OperationalError("down")),
        pytest.raises(OperationalError),
    ):
        _apply(open_job)

    assert stored_cvs(cv_dir) == []


def test_nfr7_9_the_cv_is_deleted_when_the_job_lock_times_out(open_job, cv_dir):
    @contextmanager
    def lock_that_times_out():
        yield
        # Raised on the way out, as core.locking.locked() turns a lock timeout into TryAgain.
        raise TryAgain()

    with mock.patch.object(services, "locked", lock_that_times_out), pytest.raises(TryAgain):
        _apply(open_job)

    assert stored_cvs(cv_dir) == []


def test_the_original_error_is_kept_when_deleting_the_cv_also_fails(db, frozen_now):
    closed = make_job(status="closed", published_at=frozen_now)

    with (
        mock.patch("django.core.files.storage.FileSystemStorage.delete", side_effect=OSError),
        pytest.raises(Conflict),
    ):
        _apply(closed)


def _rendered_apply_lines(caplog) -> list[str]:
    formatter = JsonFormatter()
    lines = []
    for record in caplog.records:
        if record.name == "applications.apply":
            RequestIdFilter().filter(record)
            PersonalDataFilter().filter(record)
            lines.append(formatter.format(record))
    return lines


def test_nfr6_6_apply_logs_ids_and_the_result_but_no_name_email_or_file_name(
    open_job, caplog, frozen_now
):
    closed = make_job(status="closed", published_at=frozen_now)
    with caplog.at_level(logging.INFO, logger="applications.apply"):
        application = _apply(open_job)
        with pytest.raises(Conflict):
            _apply(closed)

    created, refused = (json.loads(line) for line in _rendered_apply_lines(caplog))
    assert created["message"] == refused["message"] == "application.apply"
    assert (created["job_id"], created["application_id"], created["result"]) == (
        open_job.id,
        application.id,
        "created",
    )
    assert (refused["job_id"], refused["result"]) == (closed.id, "conflict")
    assert "application_id" not in refused
    text = "\n".join(_rendered_apply_lines(caplog))
    for private in (BANGLA_NAME, NUSRAT, CV_NAME, application.cv_file):
        assert private not in text


def test_nfr6_5_pdf_reader_warnings_that_quote_the_file_are_not_logged(open_job, caplog):
    from rest_framework.exceptions import ValidationError

    with caplog.at_level(logging.INFO), pytest.raises(ValidationError):
        _apply(open_job, cv_file=upload("cv.pdf", fixture_bytes("image.png")))

    assert [record for record in caplog.records if record.name.startswith("pypdf")] == []


def test_nfr6_6_a_refused_csrf_check_is_logged_as_csrf_failed(csrf_client, open_job, caplog):
    with caplog.at_level(logging.INFO, logger="applications.apply"):
        apply_api(csrf_client, open_job.id, csrf=False)

    [line] = _rendered_apply_lines(caplog)
    assert json.loads(line)["result"] == "csrf_failed"


def test_nfr9_4_a_5_mib_cv_arrives_as_a_temporary_file_not_in_memory(csrf_client, open_job):
    received = []
    real_apply = services._apply

    def spy(job_id, full_name, email, cv_file, now):
        received.append(type(cv_file))
        return real_apply(job_id, full_name, email, cv_file, now)

    with mock.patch.object(services, "_apply", spy):
        response = apply_api(csrf_client, open_job.id, cv=upload("cv.pdf", padded_pdf(FIVE_MIB)))

    assert response.status_code == 201
    assert received == [TemporaryUploadedFile]


def test_every_model_change_has_a_committed_migration(db):
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)
