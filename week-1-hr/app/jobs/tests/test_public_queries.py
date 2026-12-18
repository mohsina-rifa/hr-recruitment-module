"""NFR8.4: the public list is filtered in the database before paging, with a fixed number of
queries however many jobs there are, and the "full" test is part of that one query."""

from datetime import timedelta
from unittest import mock

import pytest
from django.db.models import Case, F, Value, When

from jobs.tests.factories import make_published_job


@pytest.mark.parametrize("job_count", [1, 30])
def test_the_public_list_api_uses_two_queries_whatever_the_number_of_jobs(
    db, api_client, django_assert_num_queries, frozen_now, job_count
):
    for number in range(job_count):
        make_published_job(frozen_now - timedelta(minutes=number))

    # One count for the total, one select for the page.
    with django_assert_num_queries(2):
        response = api_client.get("/api/v1/public/jobs", {"q": "developer", "page_size": 100})

    assert response.json()["count"] == job_count


def test_the_job_list_page_uses_a_fixed_number_of_queries(
    db, client, django_assert_num_queries, frozen_now
):
    for number in range(25):
        make_published_job(frozen_now - timedelta(minutes=number))

    # Departments and locations for the form, then the count and the page.
    with django_assert_num_queries(4):
        assert client.get("/").status_code == 200


def test_full_jobs_are_left_out_in_sql_so_the_total_and_pages_stay_right(
    db, api_client, frozen_now
):
    full = make_published_job(frozen_now, title="Full", openings=1)
    for number in range(3):
        make_published_job(frozen_now - timedelta(minutes=number + 1), openings=2)

    # An injected count: "Full" has hired every opening, the others have hired nobody.
    hired = Case(When(title="Full", then=F("openings")), default=Value(0))
    with mock.patch("applications.selectors.hired_count_subquery", return_value=hired):
        body = api_client.get("/api/v1/public/jobs", {"page_size": 2}).json()

    assert body["count"] == 3
    assert len(body["results"]) == 2
    assert full.id not in [job["id"] for job in body["results"]]


def test_the_open_filter_index_exists_on_the_job_table(db):
    from django.db import connection

    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(cursor, "jobs_job")

    assert constraints["job_open_filter"]["columns"] == ["status", "deadline", "published_at"]
    assert constraints["job_open_filter"]["index"] is True
