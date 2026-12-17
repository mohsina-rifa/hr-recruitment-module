"""US2.3 Share a search and read a job, plus AC1.4.7 (drafts are never public).

"Today" is Sunday 14 June 2026 in Dhaka (frozen_now). Sharing the link in another
browser (AC2.3.1) and reloading (AC2.3.2) are also run in a real browser in
e2e/tests/public-jobs.spec.ts; here the server side of both is checked.
"""

from unittest import mock

from django.db.models import Value

from core.tests.support import assert_error
from jobs.tests.factories import make_job, make_published_job


def _page(client, job_id):
    return client.get(f"/jobs/{job_id}")


def test_ac2_3_1_the_same_search_link_gives_the_same_results_in_a_new_browser(
    db, client, frozen_now
):
    from django.test import Client

    make_published_job(frozen_now, title="Support Lead", department="Support", location="Sylhet")
    make_published_job(frozen_now, title="Support Agent", department="Support", location="Dhaka")
    make_published_job(frozen_now, title="Engineer", department="Engineering", location="Sylhet")
    link = "/?q=support&department=Support&location=Sylhet&ordering=-published_at&page=1"

    first = client.get(link).content.decode()
    second = Client().get(link).content.decode()

    assert "Support Lead" in first
    assert "Support Agent" not in first
    assert "Engineer<" not in first
    assert first == second


def test_ac2_3_2_reloading_a_results_page_keeps_the_filters_filled_in(db, client, frozen_now):
    make_published_job(frozen_now, title="Contract tester", employment_type="contract")
    params = {
        "q": "tester",
        "employment_type": "contract",
        "salary_min": "10000",
        "salary_max": "99000",
    }

    page = client.get("/", params).content.decode()
    reloaded = client.get("/", params).content.decode()

    assert 'value="tester"' in page
    assert '<option value="contract" selected>' in page
    assert 'value="10000"' in page
    assert 'value="99000"' in page
    assert "Contract tester" in page
    assert page == reloaded


def test_ac2_3_3_an_open_jobs_page_shows_all_details_and_the_apply_form(db, client, frozen_now):
    job = make_published_job(
        frozen_now,
        title="QA Engineer",
        description="Tests every release.",
        department="Quality",
        location="Chattogram",
        employment_type="contract",
        salary_min=45000,
        salary_max=65000,
        openings=3,
        deadline="2026-06-30",
    )

    response = _page(client, job.id)

    assert response.status_code == 200
    page = response.content.decode()
    for text in ("QA Engineer", "Tests every release.", "Quality", "Chattogram", "Contract"):
        assert text in page
    for text in ("45,000", "65,000", "30 June 2026", "3"):
        assert text in page
    assert 'data-testid="job-apply-section"' in page
    assert 'data-testid="job-closed-notice"' not in page


def test_ac2_3_3_the_public_job_api_returns_all_details_with_the_open_state(
    db, api_client, frozen_now
):
    job = make_published_job(frozen_now, title="QA Engineer")

    response = api_client.get(f"/api/v1/public/jobs/{job.id}")

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "QA Engineer"
    assert (body["is_open"], body["closed_reason"]) == (True, None)
    assert "status" not in body
    assert "created_at" not in body


def test_ac2_3_4_a_closed_jobs_page_shows_a_closed_notice_and_no_apply_button(
    db, client, frozen_now
):
    job = make_job(title="Closed by hand", status="closed", published_at=frozen_now)

    response = _page(client, job.id)

    assert response.status_code == 200
    page = response.content.decode()
    assert 'data-testid="job-closed-notice"' in page
    assert "Closed by hand" in page
    assert 'data-testid="job-apply-section"' not in page
    assert "Apply" not in page


def test_ac2_3_4_a_closed_job_reads_as_closed_by_the_recruiter_in_the_api(
    db, api_client, frozen_now
):
    job = make_job(status="closed", published_at=frozen_now)

    body = api_client.get(f"/api/v1/public/jobs/{job.id}").json()

    assert (body["is_open"], body["closed_reason"]) == (False, "closed_by_recruiter")


def test_ac2_3_5_interim_full_job_shows_notice_with_injected_hired_count(
    db, client, api_client, frozen_now
):
    # Interim: a job becomes full only through hiring (u6-offers runs the named AC2.3.5).
    job = make_published_job(frozen_now, title="Full job", openings=2)

    with (
        mock.patch("applications.selectors.hired_count_subquery", return_value=Value(2)),
        mock.patch("applications.selectors.hired_count", return_value=2),
    ):
        page = _page(client, job.id).content.decode()
        body = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
        listed = api_client.get("/api/v1/public/jobs").json()["results"]

    assert "All openings are filled" in page
    assert 'data-testid="job-apply-section"' not in page
    assert (body["is_open"], body["closed_reason"]) == (False, "full")
    assert listed == []


def test_ac2_3_6_the_closed_notice_says_its_meaning_in_words(db, client, frozen_now):
    past = make_published_job(frozen_now, title="Past", deadline="2026-06-13")
    by_hand = make_job(title="By hand", status="closed", published_at=frozen_now)

    past_page = _page(client, past.id).content.decode()
    by_hand_page = _page(client, by_hand.id).content.decode()

    assert "Applications closed on 13 June 2026" in past_page
    assert "This job was closed by the recruiter" in by_hand_page
    assert "Applications are no longer accepted" in by_hand_page


def test_ac2_3_7_a_script_in_the_description_is_shown_as_plain_text(db, client, frozen_now):
    job = make_published_job(frozen_now, description="Hello <script>alert(1)</script> world")

    page = _page(client, job.id).content.decode()

    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page


def test_ac2_3_8_an_unknown_job_id_shows_a_404_page_with_a_link_back(db, client, frozen_now):
    response = _page(client, 999999)

    assert response.status_code == 404
    page = response.content.decode()
    assert "Job not found" in page
    assert 'href="/"' in page


def test_ac2_3_8_a_draft_job_id_shows_the_404_page(db, client, frozen_now):
    draft = make_job()

    response = _page(client, draft.id)

    assert response.status_code == 404
    assert "Job not found" in response.content.decode()


def test_ac1_4_7_draft_job_is_not_found_and_not_listed(db, client, api_client, frozen_now):
    draft = make_job(title="Hidden draft vacancy")

    assert _page(client, draft.id).status_code == 404
    assert_error(api_client.get(f"/api/v1/public/jobs/{draft.id}"), 404, "not_found")
    searched = api_client.get("/api/v1/public/jobs", {"q": "Hidden draft"}).json()
    assert searched["results"] == []
    assert "Hidden draft vacancy" not in client.get("/", {"q": "Hidden draft"}).content.decode()


def test_unknown_public_job_in_the_api_answers_404_with_the_error_body(db, api_client):
    assert_error(api_client.get("/api/v1/public/jobs/999999"), 404, "not_found")
