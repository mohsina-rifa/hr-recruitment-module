"""US3.3 Only a real PDF or DOCX of at most 5 MB, judged by content, stored privately."""

from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings

from applications.tests.support import (
    FIVE_MIB,
    apply_api,
    fixture_bytes,
    padded_pdf,
    stored_cvs,
    upload,
)
from core.tests.support import assert_error

TYPE_MESSAGE = "Please choose a PDF or DOCX file."
SIZE_MESSAGE = "Your CV must be 5 MB or smaller."
EMPTY_MESSAGE = "Your CV file is empty."
BODY_LIMIT = FIVE_MIB + 64 * 1024


def _refused_cv(response, message, cv_dir):
    body = assert_error(response, 422, "validation_error", "cv")
    assert body["fields"]["cv"] == [message]
    assert stored_cvs(cv_dir) == []


def test_ac3_3_1_a_real_docx_cv_is_accepted(csrf_client, open_job, cv_dir):
    from applications.models import Application

    response = apply_api(csrf_client, open_job.id, cv=upload("cv.docx", fixture_bytes("real.docx")))

    assert response.status_code == 201, response.content
    application = Application.objects.get()
    assert application.cv_type == "docx"
    assert stored_cvs(cv_dir) == [application.cv_file]
    assert application.cv_file.endswith(".docx")


def test_ac3_3_2_a_png_image_renamed_to_cv_pdf_answers_422_naming_cv(csrf_client, open_job, cv_dir):
    cv = upload("cv.pdf", fixture_bytes("image.png"))

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), TYPE_MESSAGE, cv_dir)


def test_ac3_3_3_a_text_file_starting_with_pdf_marker_answers_422_naming_cv(
    csrf_client, open_job, cv_dir
):
    cv = upload("cv.pdf", fixture_bytes("fake-pdf.txt"))

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), TYPE_MESSAGE, cv_dir)


def test_ac3_3_4_an_xlsx_file_renamed_to_cv_docx_answers_422_naming_cv(
    csrf_client, open_job, cv_dir
):
    cv = upload("cv.docx", fixture_bytes("sheet.xlsx"))

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), TYPE_MESSAGE, cv_dir)


def test_ac3_3_5_an_empty_file_answers_422_naming_cv(csrf_client, open_job, cv_dir):
    cv = upload("cv.pdf", b"")

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), EMPTY_MESSAGE, cv_dir)


def test_ac3_3_6_a_pdf_of_exactly_5_mib_is_accepted(csrf_client, open_job, cv_dir):
    from applications.models import Application

    cv = upload("cv.pdf", padded_pdf(FIVE_MIB))

    response = apply_api(csrf_client, open_job.id, cv=cv)

    assert response.status_code == 201, response.content
    application = Application.objects.get()
    assert application.cv_size == FIVE_MIB
    assert (cv_dir / application.cv_file).stat().st_size == FIVE_MIB


def test_ac3_3_7_refuses_a_pdf_of_5_mib_plus_one_byte(csrf_client, open_job, cv_dir):
    cv = upload("cv.pdf", padded_pdf(FIVE_MIB + 1))

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), SIZE_MESSAGE, cv_dir)


def test_ac3_3_8_an_accepted_cv_cannot_be_reached_by_any_public_url(
    csrf_client, client, open_job, cv_dir
):
    from applications.models import Application

    cv = upload("../../static/my cv.pdf")
    assert apply_api(csrf_client, open_job.id, cv=cv).status_code == 201
    application = Application.objects.get()

    assert application.cv_file != "my cv.pdf"
    assert application.cv_original_name == "my cv.pdf"
    stored = cv_dir / application.cv_file
    assert stored.is_file()
    for public_root in (Path(settings.STATIC_ROOT), *map(Path, settings.STATICFILES_DIRS)):
        assert not stored.resolve().is_relative_to(public_root.resolve())
    for url in (
        f"/static/{application.cv_file}",
        f"/static/cvs/{application.cv_file}",
        f"/media/{application.cv_file}",
        f"/media/cvs/{application.cv_file}",
        f"/cvs/{application.cv_file}",
        f"/private/cvs/{application.cv_file}",
        f"/static/{application.cv_original_name}",
    ):
        assert client.get(url).status_code == 404, url


@pytest.mark.parametrize("name", ["encrypted.pdf", "truncated.pdf", "zipbomb.docx"])
def test_unreadable_or_oversized_inside_cvs_answer_422_naming_cv(
    csrf_client, open_job, cv_dir, name
):
    cv = upload(name, fixture_bytes(name))

    _refused_cv(apply_api(csrf_client, open_job.id, cv=cv), TYPE_MESSAGE, cv_dir)


def test_a_missing_cv_answers_422_naming_cv(csrf_client, open_job, cv_dir):
    _refused_cv(apply_api(csrf_client, open_job.id, cv=False), TYPE_MESSAGE, cv_dir)


def test_an_oversize_body_is_refused_with_422_cv_before_it_is_parsed(csrf_client, open_job, cv_dir):
    from rest_framework.parsers import MultiPartParser

    cv = upload("cv.pdf", padded_pdf(BODY_LIMIT + 1))

    # No CSRF token either: the size check comes before anything reads the body.
    with mock.patch.object(MultiPartParser, "parse") as parse:
        response = apply_api(csrf_client, open_job.id, cv=cv, csrf=False)

    _refused_cv(response, SIZE_MESSAGE, cv_dir)
    parse.assert_not_called()


@pytest.mark.parametrize("content_length", ["", "not-a-number"])
def test_an_upload_without_a_usable_size_header_is_refused_with_422_cv_and_stores_nothing(
    csrf_client, open_job, cv_dir, content_length
):
    # With no usable Content-Length the body guard cannot measure the request, so the CV
    # size check after parsing is the backstop that refuses the file.
    from applications.models import Application

    cv = upload("cv.pdf", padded_pdf(BODY_LIMIT + 1))

    response = apply_api(csrf_client, open_job.id, cv=cv, CONTENT_LENGTH=content_length)

    _refused_cv(response, SIZE_MESSAGE, cv_dir)
    assert not Application.objects.exists()
