"""US4.1 See every applicant on one screen: the list API and the server-rendered page.

AC4.1.10-AC4.1.13 are about the browser while it waits or fails; they are tested in
web/tests/applicants-panel.test.js and e2e/tests/pipeline.spec.ts.
"""

import re
from datetime import timedelta

import pytest

from applications.tests.support import STEPS, make_application
from core.tests.support import FROZEN_NOW, assert_error
from jobs.tests.factories import make_published_job

LIST = "/api/v1/applications"
PAGE = "/recruiter/applicants"
ROW_KEYS = {
    "id",
    "full_name",
    "job",
    "step",
    "rejected_from",
    "created_at",
    "version",
    "allowed_moves",
}


@pytest.fixture
def two_jobs(db):
    return (
        make_published_job(FROZEN_NOW, title="Backend Developer"),
        make_published_job(FROZEN_NOW, title="QA Engineer"),
    )


def _ids(response):
    assert response.status_code == 200, response.content
    return [row["id"] for row in response.json()["results"]]


def test_ac4_1_1_every_applicant_is_listed_with_name_job_step_and_applied_date_paged(
    recruiter_client, two_jobs
):
    backend, qa = two_jobs
    nusrat = make_application(backend, full_name="নুসরাত জাহান")
    make_application(qa, "screening")

    body = recruiter_client.get(LIST).json()

    assert (body["count"], body["page"], body["page_size"]) == (2, 1, 20)
    row = next(row for row in body["results"] if row["id"] == nusrat.id)
    assert set(row) == ROW_KEYS
    assert row["full_name"] == "নুসরাত জাহান"
    assert row["job"] == {"id": backend.id, "title": "Backend Developer"}
    assert (row["step"], row["version"]) == ("applied", 1)
    assert row["created_at"] == "2026-06-14T04:00:00Z"


def test_ac4_1_2_the_count_for_each_of_the_seven_steps_adds_up_to_the_total(
    recruiter_client, two_jobs
):
    backend, qa = two_jobs
    for step in ("applied", "applied", "screening", "interview", "hired", "withdrawn"):
        make_application(backend, step)
    make_application(backend, "rejected", rejected_from="screening")
    make_application(qa, "offer")

    body = recruiter_client.get(LIST).json()

    assert body["counts"] == {
        "applied": 2,
        "screening": 1,
        "interview": 1,
        "offer": 1,
        "hired": 1,
        "rejected": 1,
        "withdrawn": 1,
    }
    assert body["total"] == sum(body["counts"].values()) == 8


def test_ac4_1_2_counts_follow_the_job_filter_but_not_the_step_filter(recruiter_client, two_jobs):
    backend, qa = two_jobs
    make_application(backend, "applied")
    make_application(backend, "screening")
    make_application(qa, "screening")

    body = recruiter_client.get(LIST, {"job": backend.id, "step": "screening"}).json()

    assert body["count"] == 1
    assert body["counts"]["applied"] == 1
    assert body["counts"]["screening"] == 1
    assert body["total"] == 2


def test_ac4_1_3_job_and_step_filters_list_only_matching_applicants(recruiter_client, two_jobs):
    backend, qa = two_jobs
    match = make_application(backend, "screening")
    make_application(backend, "applied")
    make_application(qa, "screening")

    assert _ids(recruiter_client.get(LIST, {"job": backend.id, "step": "screening"})) == [match.id]


def test_ac4_1_4_newest_and_oldest_sort_by_applied_date_with_the_id_as_tiebreaker(
    recruiter_client, two_jobs
):
    backend, _ = two_jobs
    early = make_application(backend, created_at=FROZEN_NOW - timedelta(days=1))
    same_a = make_application(backend)
    same_b = make_application(backend)

    assert _ids(recruiter_client.get(LIST)) == [same_b.id, same_a.id, early.id]
    assert _ids(recruiter_client.get(LIST, {"sort": "newest"})) == [same_b.id, same_a.id, early.id]
    assert _ids(recruiter_client.get(LIST, {"sort": "oldest"})) == [early.id, same_a.id, same_b.id]


def test_ac4_1_5_an_applicant_at_screening_is_offered_only_the_screening_moves(
    recruiter_client, two_jobs
):
    make_application(two_jobs[0], "screening")

    [row] = recruiter_client.get(LIST).json()["results"]

    assert row["allowed_moves"] == [
        {"to_step": "interview", "kind": "forward", "reason_required": False},
        {"to_step": "applied", "kind": "back", "reason_required": True},
        {"to_step": "rejected", "kind": "reject", "reason_required": False},
        {"to_step": "withdrawn", "kind": "withdraw", "reason_required": True},
    ]


@pytest.mark.parametrize("step", ["hired", "withdrawn"])
def test_ac4_1_6_an_applicant_at_hired_or_withdrawn_is_offered_no_move(
    recruiter_client, two_jobs, step
):
    make_application(two_jobs[0], step)

    [row] = recruiter_client.get(LIST).json()["results"]

    assert row["allowed_moves"] == []


def test_ac4_1_7_no_applicants_matching_the_filter_gives_an_empty_list(recruiter_client, two_jobs):
    make_application(two_jobs[0], "applied")

    body = recruiter_client.get(LIST, {"step": "offer"}).json()

    assert (body["count"], body["results"]) == (0, [])


def test_ac4_1_7_a_well_formed_job_id_that_does_not_exist_gives_an_empty_list(recruiter_client):
    body = recruiter_client.get(LIST, {"job": 999999}).json()

    assert (body["count"], body["total"]) == (0, 0)
    assert set(body["counts"]) == set(STEPS)


def test_ac4_1_8_a_page_size_of_101_answers_422_naming_page_size(recruiter_client):
    assert_error(
        recruiter_client.get(LIST, {"page_size": 101}), 422, "validation_error", "page_size"
    )


def test_ac4_1_9_the_next_page_shows_the_next_applicants_and_keeps_the_filters(
    recruiter_client, two_jobs
):
    backend, qa = two_jobs
    rows = [make_application(backend, "screening") for _ in range(3)]
    make_application(qa, "screening")
    query = {"job": backend.id, "step": "screening", "page_size": 2}

    first = _ids(recruiter_client.get(LIST, {**query, "page": 1}))
    second = _ids(recruiter_client.get(LIST, {**query, "page": 2}))

    assert first + second == [row.id for row in reversed(rows)]


def test_a_page_past_the_end_falls_back_to_page_1(recruiter_client, two_jobs):
    only = make_application(two_jobs[0])

    response = recruiter_client.get(LIST, {"page": 9})

    assert response.json()["page"] == 1
    assert _ids(response) == [only.id]


@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({"job": "abc"}, "job"),
        ({"job": 0}, "job"),
        ({"step": "archived"}, "step"),
        ({"sort": "name"}, "sort"),
        ({"page": "x"}, "page"),
    ],
)
def test_a_malformed_filter_answers_422_naming_that_field(recruiter_client, params, field):
    assert_error(recruiter_client.get(LIST, params), 422, "validation_error", field)


def test_every_bad_filter_is_named_in_one_answer(recruiter_client):
    body = assert_error(
        recruiter_client.get(LIST, {"job": "abc", "step": "x", "page_size": 0}),
        422,
        "validation_error",
    )

    assert {"job", "step", "page_size"} <= set(body["fields"])


# The page: complete when it arrives, so it works with JavaScript off (W5).


def test_the_applicants_page_shows_rows_counts_and_the_filter_form(recruiter_client, two_jobs):
    backend, _ = two_jobs
    make_application(backend, "screening", full_name="Arif Hossain")

    html = recruiter_client.get(PAGE).content.decode()

    assert "Arif Hossain" in html
    assert "Backend Developer" in html
    assert "Screening" in html
    assert '<form method="get"' in html
    assert 'name="job"' in html
    assert 'name="step"' in html
    assert 'name="sort"' in html
    assert 'href="/recruiter/applicants"' in html


def test_ac3_1_4_a_bangla_name_is_shown_unchanged_to_the_recruiter(recruiter_client, two_jobs):
    make_application(two_jobs[0], full_name="নুসরাত জাহান")

    assert "নুসরাত জাহান" in recruiter_client.get(PAGE).content.decode()


def test_the_applicants_page_keeps_the_filters_in_the_next_page_link(recruiter_client, two_jobs):
    backend, _ = two_jobs
    for _ in range(3):
        make_application(backend, "screening")

    html = recruiter_client.get(PAGE, {"job": backend.id, "step": "screening", "page_size": 2})

    text = html.content.decode()
    assert f"job={backend.id}&amp;step=screening&amp;page_size=2&amp;page=2" in text


def test_the_applicants_page_shows_the_empty_state_when_nothing_matches(recruiter_client, db):
    html = recruiter_client.get(PAGE, {"step": "hired"}).content.decode()

    assert "No applicants match these filters." in html


def test_the_applicants_page_with_a_malformed_filter_answers_422_with_a_message(recruiter_client):
    response = recruiter_client.get(PAGE, {"job": "abc"})

    assert response.status_code == 422
    assert "Some filters are not valid" in response.content.decode()


def test_a_signed_out_visitor_opening_the_applicants_page_is_sent_to_sign_in(client, db):
    response = client.get(PAGE)

    assert response.status_code == 302
    assert response["Location"] == "/login?next=/recruiter/applicants"


def test_an_interviewer_opening_the_applicants_page_answers_403(interviewer_client):
    assert interviewer_client.get(PAGE).status_code == 403


def test_the_recruiter_header_links_jobs_and_applicants(recruiter_client, db):
    html = recruiter_client.get(PAGE).content.decode()

    assert re.search(r'href="/recruiter/"\s*>Jobs', html)
    assert re.search(r'href="/recruiter/applicants"\s+aria-current="page"', html)
