"""BR4.1-BR4.3, NFR5.14, NFR5.15, NFR5.19: the CV check and the private folder, without the
database."""

import io
import logging
import zipfile
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from applications import cv
from applications.rules import CV_EMPTY_MESSAGE, CV_SIZE_MESSAGE, CV_TYPE_MESSAGE
from applications.tests.support import FIVE_MIB, fixture_bytes, padded_pdf
from core.errors import Invalid


def _file(content: bytes, name: str = "cv.pdf") -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content)


def _refusal(content: bytes, name: str = "cv.pdf") -> str:
    with pytest.raises(Invalid) as refused:
        cv.detect_cv_type(_file(content, name))
    return refused.value.fields["cv"][0]


@pytest.mark.parametrize(("name", "kind"), [("real.pdf", "pdf"), ("real.docx", "docx")])
def test_br4_2_a_real_pdf_or_docx_is_recognised_by_its_content(name, kind):
    assert cv.detect_cv_type(_file(fixture_bytes(name))) == kind


@pytest.mark.parametrize(("name", "upload_name"), [("real.pdf", "cv.docx"), ("real.docx", "cv")])
def test_br4_2_the_uploaded_name_does_not_decide_the_type(name, upload_name):
    assert cv.detect_cv_type(_file(fixture_bytes(name), upload_name)) == name.split(".")[1]


@pytest.mark.parametrize(
    "name",
    ["encrypted.pdf", "truncated.pdf", "fake-pdf.txt", "image.png", "sheet.xlsx", "zipbomb.docx"],
)
def test_br4_2_files_that_are_not_a_readable_pdf_or_docx_are_refused(name):
    assert _refusal(fixture_bytes(name)) == CV_TYPE_MESSAGE


def test_br4_1_an_empty_file_is_refused_as_empty():
    assert _refusal(b"") == CV_EMPTY_MESSAGE


def test_br4_1_a_one_byte_file_passes_the_size_check_and_is_refused_for_its_type():
    assert _refusal(b"%") == CV_TYPE_MESSAGE


def test_br4_1_a_pdf_of_exactly_5_mib_is_accepted():
    assert cv.detect_cv_type(_file(padded_pdf(FIVE_MIB))) == "pdf"


def test_br4_1_a_pdf_of_5_mib_plus_one_byte_is_refused_for_its_size():
    assert _refusal(padded_pdf(FIVE_MIB + 1)) == CV_SIZE_MESSAGE


def test_detect_cv_type_leaves_the_file_rewound_for_the_copy_to_storage():
    upload = _file(fixture_bytes("real.docx"))

    cv.detect_cv_type(upload)

    assert upload.tell() == 0


def test_nfr5_19_the_zip_bomb_would_open_as_docx_without_the_expanded_size_limit():
    bomb = io.BytesIO(fixture_bytes("zipbomb.docx"))

    assert cv.zip_within_limits(bomb) is False
    with mock.patch.object(cv, "zip_within_limits", return_value=True):
        assert cv.detect_cv_type(_file(fixture_bytes("zipbomb.docx"), "cv.docx")) == "docx"


def _zip(members: int, member_size: int = 0) -> io.BytesIO:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for index in range(members):
            archive.writestr(f"part{index}.xml", b" " * member_size)
    return buffer


def test_nfr5_19_a_zip_of_1000_members_is_within_limits_and_1001_is_not():
    assert cv.zip_within_limits(_zip(1000)) is True
    assert cv.zip_within_limits(_zip(1001)) is False


def test_nfr5_19_a_zip_expanding_to_exactly_50_mib_is_within_limits():
    assert cv.zip_within_limits(_zip(1, cv.ZIP_MAX_EXPANDED_BYTES)) is True
    assert cv.zip_within_limits(_zip(1, cv.ZIP_MAX_EXPANDED_BYTES + 1)) is False


@pytest.mark.parametrize(
    ("uploaded", "expected"),
    [
        ("my cv.pdf", "my cv.pdf"),
        ("../../etc/passwd", "passwd"),
        ("C:\\Users\\Nusrat\\cv.docx", "cv.docx"),
        ("cv\x00\x1f\x7f.pdf", "cv.pdf"),
        ("cv" + chr(0x202E) + "fdp.exe", "cvfdp.exe"),
        ("নুসরাত সিভি.pdf", "নুসরাত সিভি.pdf"),
        ("  spaced.pdf  ", "spaced.pdf"),
    ],
)
def test_br4_3_clean_filename_keeps_only_a_safe_label(uploaded, expected):
    assert cv.clean_filename(uploaded, "pdf") == expected


def test_br4_3_clean_filename_cuts_to_150_characters():
    assert cv.clean_filename("a" * 200 + ".pdf", "pdf") == "a" * 150


@pytest.mark.parametrize("uploaded", ["", None, "../", "\x00\x01", "folder/   "])
def test_br4_3_clean_filename_falls_back_to_cv_and_the_type(uploaded):
    assert cv.clean_filename(uploaded, "docx") == "cv.docx"


def test_nfr5_15_a_stored_cv_gets_a_random_name_in_the_private_folder_readable_by_the_app_only(
    cv_dir,
):
    upload = _file(fixture_bytes("real.pdf"), "../my cv.pdf")

    name = cv.store_cv(cv.CheckedCv(file=upload, kind="pdf"))

    stored = cv_dir / name
    assert stored.read_bytes() == fixture_bytes("real.pdf")
    assert name.endswith(".pdf") and len(name) == len("0" * 32 + ".pdf")
    assert stored.stat().st_mode & 0o777 == 0o600


def test_br3_3_delete_cv_ignores_a_file_that_is_already_gone(cv_dir):
    cv.delete_cv("0" * 32 + ".pdf")


def test_br3_3_delete_cv_logs_and_does_not_raise_when_the_disk_refuses(caplog):
    with (
        mock.patch("django.core.files.storage.FileSystemStorage.delete", side_effect=OSError),
        caplog.at_level(logging.WARNING, logger="applications.cv"),
    ):
        cv.delete_cv("0" * 32 + ".pdf")

    assert [record.getMessage() for record in caplog.records] == ["application.cv_delete_failed"]
