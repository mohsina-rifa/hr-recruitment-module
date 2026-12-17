"""US3.4 Never lose my answers, with JavaScript off: the apply form on the job page.

The browser-side checks (AC3.4.1, AC3.4.2, AC3.4.7) need JavaScript and run in
web/tests/apply-form.test.js and e2e/tests/apply.spec.ts; here the server side of the
form is checked: what it asks for, its answers and the page it shows after each result.
"""

import re

from django.test import Client

from applications.tests.support import FIVE_MIB, NUSRAT, fixture_bytes, padded_pdf, upload
from jobs.tests.factories import make_job

CONFIRMATION = "Thank you. Your application has been received."
FIELD_NAMES = re.compile(r'<(?:input|select|textarea)[^>]*\bname="([^"]+)"')
SHOWN_CONFIRMATION = re.compile(
    r'<div(?![^>]*\shidden\s)[^>]*data-testid="apply-confirmation"[^>]*>'
)


def _form_html(page: str) -> str:
    match = re.search(r'<form[^>]*data-testid="apply-form".*?</form>', page, re.S)
    assert match, "no apply form on the page"
    return match.group(0)


def _post(client, job_id, **fields):
    data = {"full_name": "Nusrat Jahan", "email": NUSRAT, "cv": upload()}
    data.update(fields)
    return client.post(f"/jobs/{job_id}/apply", {k: v for k, v in data.items() if v is not None})


def test_ac3_1_5_the_apply_form_asks_only_for_full_name_email_and_cv(client, open_job):
    form = _form_html(client.get(f"/jobs/{open_job.id}").content.decode())

    names = set(FIELD_NAMES.findall(form)) - {"csrfmiddlewaretoken"}
    assert names == {"full_name", "email", "cv"}
    assert "phone" not in form.lower()
    assert f'action="/jobs/{open_job.id}/apply"' in form
    assert 'method="post"' in form
    assert 'enctype="multipart/form-data"' in form
    assert 'accept=".pdf,.docx"' in form
    for label in ("Full name", "Email", "CV (PDF or DOCX, up to 5 MB)"):
        assert f">{label}</label>" in form


def test_a_closed_jobs_page_has_no_apply_form(db, client, frozen_now):
    closed = make_job(status="closed", published_at=frozen_now)

    page = client.get(f"/jobs/{closed.id}").content.decode()

    assert 'data-testid="apply-form"' not in page


def test_ac3_4_6_success_answers_303_and_the_job_page_shows_the_confirmation_once(client, open_job):
    response = _post(client, open_job.id)

    assert response.status_code == 303
    assert response["Location"] == f"/jobs/{open_job.id}"
    page = client.get(f"/jobs/{open_job.id}").content.decode()
    assert CONFIRMATION in page
    assert SHOWN_CONFIRMATION.search(page)
    assert 'data-testid="apply-form"' not in page
    reloaded = client.get(f"/jobs/{open_job.id}").content.decode()
    # The form page keeps a hidden copy that the form script shows after a 201.
    assert not SHOWN_CONFIRMATION.search(reloaded)
    assert 'data-testid="apply-form"' in reloaded


def test_ac3_1_4_a_bangla_name_shown_back_on_the_form_is_unchanged_and_escaped(client, open_job):
    response = _post(client, open_job.id, full_name="নুসরাত <b>জাহান</b>", cv="")

    page = response.content.decode()
    assert response.status_code == 422
    assert 'value="নুসরাত &lt;b&gt;জাহান&lt;/b&gt;"' in page
    assert "<b>জাহান</b>" not in page


def test_ac3_4_3_a_refused_cv_keeps_name_and_email_and_shows_the_message_beside_cv(
    client, open_job
):
    response = _post(client, open_job.id, cv=upload("cv.pdf", fixture_bytes("image.png")))

    assert response.status_code == 422
    form = _form_html(response.content.decode())
    assert 'value="Nusrat Jahan"' in form
    assert f'value="{NUSRAT}"' in form
    assert re.search(
        r'id="apply-cv-error"[^>]*>\s*Please choose a PDF or DOCX file\.\s*</p>', form
    ), form
    assert re.search(r'<input[^>]*id="apply-cv"[^>]*aria-invalid="true"', form)
    assert 'href="#apply-cv"' in response.content.decode()


def test_ac3_4_4_a_duplicate_keeps_the_answers_and_says_the_person_already_applied(
    client, open_job
):
    assert _post(client, open_job.id).status_code == 303

    response = _post(client, open_job.id, email="NUSRAT@example.com")

    assert response.status_code == 409
    page = response.content.decode()
    assert "You have already applied for this job." in page
    form = _form_html(page)
    assert 'value="Nusrat Jahan"' in form
    assert 'value="NUSRAT@example.com"' in form


def test_ac3_4_5_focus_goes_to_the_first_field_in_error_and_each_message_is_linked(
    client, open_job
):
    response = _post(client, open_job.id, full_name="", email="no-at", cv="")

    form = _form_html(response.content.decode())
    assert len(re.findall(r"\bautofocus\b", form)) == 1
    assert re.search(r'<input[^>]*id="apply-full_name"[^>]*autofocus', form)
    for name in ("full_name", "email", "cv"):
        field = re.search(rf'<input[^>]*id="apply-{name}"[^>]*>', form).group(0)
        assert f'aria-describedby="apply-{name}-error"' in field
        assert 'aria-invalid="true"' in field


def test_a_closed_job_answers_409_with_the_no_longer_taking_applications_message(
    db, client, frozen_now
):
    closed = make_job(status="closed", published_at=frozen_now)

    response = _post(client, closed.id)

    assert response.status_code == 409
    assert "This job is no longer taking applications." in response.content.decode()


def test_a_draft_or_unknown_job_answers_the_404_page(client, db):
    draft = make_job()

    for job_id in (draft.id, 999999):
        response = _post(client, job_id)
        assert response.status_code == 404
        assert "Job not found" in response.content.decode()


def test_the_page_form_without_a_csrf_token_answers_403_and_saves_nothing(open_job):
    from applications.models import Application

    response = _post(Client(enforce_csrf_checks=True), open_job.id)

    assert response.status_code == 403
    assert not Application.objects.exists()


def test_an_oversize_body_on_the_page_address_answers_422_with_the_size_message(open_job, cv_dir):
    # No CSRF token: the size check comes before the body is read.
    client = Client(enforce_csrf_checks=True)
    cv = upload("cv.pdf", padded_pdf(FIVE_MIB + 64 * 1024 + 1))

    response = _post(client, open_job.id, cv=cv)

    assert response.status_code == 422
    form = _form_html(response.content.decode())
    assert "Your CV must be 5 MB or smaller." in form
    assert not cv_dir.exists() or list(cv_dir.iterdir()) == []
