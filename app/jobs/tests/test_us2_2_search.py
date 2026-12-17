"""US2.2 Search and filter jobs. "Today" is Sunday 14 June 2026 in Dhaka (frozen_now)."""

import unicodedata

import pytest

from core.tests.support import assert_error
from jobs.tests.factories import job_payload, make_published_job

LIST_API = "/api/v1/public/jobs"
BANGLA_TITLE = "জ্যেষ্ঠ সফটওয়্যার প্রকৌশলী"


def _titles(response):
    assert response.status_code == 200, response.content
    return sorted(job["title"] for job in response.json()["results"])


@pytest.fixture
def search(db, api_client, frozen_now):
    def _search(**params):
        return api_client.get(LIST_API, params)

    return _search


def test_ac2_2_1_filtering_by_department_and_location_lists_only_jobs_matching_both(
    search, frozen_now
):
    make_published_job(frozen_now, title="Both match", department="Engineering", location="Dhaka")
    make_published_job(frozen_now, title="Other city", department="Engineering", location="Sylhet")
    make_published_job(frozen_now, title="Other team", department="Support", location="Dhaka")

    assert _titles(search(department="engineering", location="DHAKA")) == ["Both match"]


def test_ac2_2_1_job_list_page_offers_departments_and_locations_of_open_jobs_only(
    db, client, frozen_now
):
    from jobs.tests.factories import make_job

    make_published_job(frozen_now, department="Engineering", location="Dhaka")
    make_job(department="Secret Draft Team", location="Draftville")

    page = client.get("/").content.decode()

    assert '<option value="Engineering"' in page
    assert '<option value="Dhaka"' in page
    assert "Secret Draft Team" not in page
    assert "Draftville" not in page


def test_ac2_2_2_salary_40000_to_60000_is_listed_for_a_search_of_55000_to_80000(search, frozen_now):
    make_published_job(frozen_now, title="Mid salary", salary_min=40000, salary_max=60000)

    assert _titles(search(salary_min=55000, salary_max=80000)) == ["Mid salary"]


def test_ac2_2_3_salary_40000_to_60000_is_not_listed_for_a_search_of_61000_to_80000(
    search, frozen_now
):
    make_published_job(frozen_now, title="Mid salary", salary_min=40000, salary_max=60000)

    assert _titles(search(salary_min=61000, salary_max=80000)) == []


def test_salary_filter_with_only_one_end_given_keeps_overlapping_jobs(search, frozen_now):
    make_published_job(frozen_now, title="Low", salary_min=20000, salary_max=30000)
    make_published_job(frozen_now, title="High", salary_min=90000, salary_max=120000)

    assert _titles(search(salary_min=50000)) == ["High"]
    assert _titles(search(salary_max=50000)) == ["Low"]
    assert _titles(search(salary_min=30000)) == ["High", "Low"]


def test_ac2_2_4_a_bangla_word_from_the_title_finds_the_job(search, frozen_now):
    make_published_job(frozen_now, title=BANGLA_TITLE)
    make_published_job(frozen_now, title="Accountant")

    assert _titles(search(q="সফটওয়্যার")) == [BANGLA_TITLE]


def test_ac2_2_4_a_bangla_keyword_typed_in_decomposed_form_still_finds_the_job(
    recruiter_client, search, frozen_now
):
    # NFC on both sides: the stored title and the keyword are compared in one form.
    decomposed = unicodedata.normalize("NFD", "কোম্পানি সচিব")
    assert decomposed != unicodedata.normalize("NFC", decomposed)
    created = recruiter_client.post("/api/v1/jobs", job_payload(title=decomposed), format="json")
    recruiter_client.post(f"/api/v1/jobs/{created.json()['id']}/publish")

    assert _titles(search(q=unicodedata.normalize("NFD", "কোম্পানি"))) == ["কোম্পানি সচিব"]


def test_ac2_2_5_an_english_keyword_differing_only_in_case_finds_the_job(search, frozen_now):
    make_published_job(frozen_now, title="Senior Python Developer")

    assert _titles(search(q="sENIOR pYTHON")) == ["Senior Python Developer"]


def test_keyword_matches_the_description_too(search, frozen_now):
    make_published_job(frozen_now, title="Analyst", description="Works with Power BI dashboards.")

    assert _titles(search(q="power bi")) == ["Analyst"]


def test_ac2_2_6_keyword_with_sql_text_is_plain_text_and_lists_no_unrelated_jobs(
    search, frozen_now
):
    make_published_job(frozen_now, title="Accountant")
    make_published_job(frozen_now, title="Driver")

    response = search(q="%' OR 1=1 --")

    assert _titles(response) == []
    assert response.json()["count"] == 0


@pytest.mark.parametrize(
    ("keyword", "expected"),
    [("%", "Save 50% on fees"), ("_", "snake_case tooling"), ("\\", "C:\\data paths")],
)
def test_searching_percent_underscore_or_backslash_matches_only_that_literal_text(
    search, frozen_now, keyword, expected
):
    for title in ("Save 50% on fees", "snake_case tooling", "C:\\data paths", "Plain title"):
        make_published_job(frozen_now, title=title)

    assert _titles(search(q=keyword)) == [expected]


def test_ac2_2_7_minimum_salary_above_maximum_answers_422_naming_the_salary_field(
    search, frozen_now
):
    response = search(salary_min=80000, salary_max=50000)

    assert_error(response, 422, "validation_error", "salary_min")


def test_ac2_2_8_an_unknown_employment_type_answers_422_naming_employment_type(search):
    assert_error(search(employment_type="internship"), 422, "validation_error", "employment_type")


def test_ac2_2_9_a_keyword_of_101_characters_answers_422_naming_the_keyword_field(search):
    assert_error(search(q="ক" * 101), 422, "validation_error", "q")


def test_a_keyword_of_exactly_100_bangla_characters_is_accepted(search, frozen_now):
    make_published_job(frozen_now, title="ক" * 100)

    assert _titles(search(q="ক" * 100)) == ["ক" * 100]


def test_employment_type_filter_lists_only_that_type(search, frozen_now):
    make_published_job(frozen_now, title="Permanent role", employment_type="permanent")
    make_published_job(frozen_now, title="Contract role", employment_type="contract")

    assert _titles(search(employment_type="contract")) == ["Contract role"]


def test_several_bad_fields_are_all_named_in_one_422(search):
    body = assert_error(
        search(q="x" * 101, salary_min=-1, page_size=0, ordering="title"), 422, "validation_error"
    )

    assert {"q", "salary_min", "page_size", "ordering"} <= set(body["fields"])


def test_ordering_other_than_newest_first_answers_422_naming_ordering(search):
    assert_error(search(ordering="title"), 422, "validation_error", "ordering")


def test_ordering_newest_first_is_accepted(search, frozen_now):
    make_published_job(frozen_now, title="Only job")

    assert _titles(search(ordering="-published_at")) == ["Only job"]


def test_job_list_page_search_with_a_bad_salary_keeps_the_answers_and_names_the_field(
    db, client, frozen_now
):
    response = client.get("/", {"q": "Kept keyword", "salary_min": "abc"})

    assert response.status_code == 422
    page = response.content.decode()
    assert 'value="Kept keyword"' in page
    assert 'id="salary_min-error"' in page
