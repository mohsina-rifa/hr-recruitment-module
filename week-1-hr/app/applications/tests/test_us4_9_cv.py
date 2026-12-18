"""US4.9 Open an applicant's CV: recruiters only, as an attachment, never cached."""

import re
from urllib.parse import quote

import pytest

from applications.services import ApplyService
from applications.tests.support import NUSRAT, fixture_bytes, stored_cvs, upload
from core.tests.support import FROZEN_NOW, assert_error

BANGLA_FILE = "নুসরাত-জাহান-সিভি.pdf"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _apply(job, name="nusrat-cv.pdf", content=None):
    cv = upload(name, content)
    return ApplyService.apply(job.id, "Nusrat Jahan", NUSRAT, cv, FROZEN_NOW)


def _cv(client, application_id):
    return client.get(f"/api/v1/applications/{application_id}/cv")


def _body(response) -> bytes:
    return b"".join(response.streaming_content)


def test_ac4_9_1_a_recruiter_downloads_the_cv_as_an_attachment_with_its_original_name(
    recruiter_client, open_job
):
    application = _apply(open_job)

    response = _cv(recruiter_client, application.id)

    assert response.status_code == 200
    assert response["Content-Disposition"] == 'attachment; filename="nusrat-cv.pdf"'
    assert response["Content-Type"] == "application/pdf"
    assert response["X-Content-Type-Options"] == "nosniff"
    assert response["Cache-Control"] == "private, no-store"
    assert _body(response) == fixture_bytes("real.pdf")


def test_ac4_9_1_a_bangla_original_name_is_sent_as_a_utf8_filename(recruiter_client, open_job):
    application = _apply(open_job, BANGLA_FILE)

    response = _cv(recruiter_client, application.id)

    assert response["Content-Disposition"].startswith("attachment; ")
    assert f"filename*=utf-8''{quote(BANGLA_FILE)}" in response["Content-Disposition"]


def test_ac4_9_1_a_docx_cv_is_sent_with_the_word_content_type(recruiter_client, open_job):
    application = _apply(open_job, "cv.docx", fixture_bytes("real.docx"))

    response = _cv(recruiter_client, application.id)

    assert response["Content-Type"] == DOCX_TYPE
    assert response["Content-Disposition"] == 'attachment; filename="cv.docx"'


def test_ac4_9_2_the_cv_endpoint_answers_401_when_no_one_is_signed_in(api_client, open_job):
    application = _apply(open_job)

    assert_error(_cv(api_client, application.id), 401, "not_authenticated")


def test_ac4_9_3_the_cv_endpoint_answers_403_for_an_interviewer(interviewer_client, open_job):
    application = _apply(open_job)

    assert_error(_cv(interviewer_client, application.id), 403, "forbidden")


def test_ac4_9_4_an_unknown_application_id_answers_404(recruiter_client):
    assert_error(_cv(recruiter_client, 999999), 404, "not_found")


def test_ac4_9_5_the_stored_file_name_is_a_generated_name_not_the_uploaded_name(
    recruiter_client, open_job, cv_dir
):
    application = _apply(open_job, BANGLA_FILE)

    assert re.fullmatch(r"[0-9a-f]{32}\.pdf", application.cv_file)
    assert stored_cvs(cv_dir) == [application.cv_file]
    assert BANGLA_FILE not in application.cv_file
    assert _cv(recruiter_client, application.id).status_code == 200


def test_a_cv_whose_stored_file_is_missing_answers_404(recruiter_client, open_job, cv_dir):
    application = _apply(open_job)
    (cv_dir / application.cv_file).unlink()

    assert_error(_cv(recruiter_client, application.id), 404, "not_found")


@pytest.mark.parametrize("method", ["post", "delete"])
def test_the_cv_address_allows_only_reading(recruiter_client, open_job, cv_dir, method):
    application = _apply(open_job)

    response = getattr(recruiter_client, method)(f"/api/v1/applications/{application.id}/cv")

    assert_error(response, 405, "method_not_allowed")
    assert stored_cvs(cv_dir) == [application.cv_file]
