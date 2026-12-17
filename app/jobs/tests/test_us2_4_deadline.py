"""US2.4 Jobs close at the Dhaka-time deadline.

The deadline 14 June means open until 23:59:59 Dhaka time (17:59:59 UTC) on 14 June.
AC2.4.1 and AC2.4.2 are applications: the rule they rest on is tested here at both
instants, and u3-apply adds the apply API tests. AC2.4.5 (moves after closing) runs
in u4-pipeline-screen, where moves exist.
"""

from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from jobs import rules
from jobs.tests.factories import make_published_job

LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)  # 23:59:59 Dhaka, 14 June
CUTOFF = datetime(2026, 6, 14, 18, 0, 0, tzinfo=UTC)  # 00:00:00 Dhaka, 15 June
ONE_MINUTE_BEFORE = datetime(2026, 6, 14, 17, 59, tzinfo=UTC)
PUBLISHED_AT = datetime(2026, 6, 1, 4, 0, tzinfo=UTC)


@pytest.fixture
def clock_at(monkeypatch):
    """Set the app's one clock to a given instant; no background job ever runs."""
    from core import time as clock

    def _set(instant):
        monkeypatch.setattr(clock, "now_utc", lambda: instant)

    return _set


def _deadline_job():
    return SimpleNamespace(status="published", deadline=date(2026, 6, 14), openings=2)


def test_ac2_4_1_rule_job_is_open_for_an_application_at_23_59_59_dhaka_on_the_deadline():
    assert rules.job_is_open(_deadline_job(), LAST_SECOND, hired=0) is True


def test_ac2_4_2_rule_job_is_closed_for_an_application_at_00_00_dhaka_the_next_day():
    assert rules.job_is_open(_deadline_job(), CUTOFF, hired=0) is False
    assert rules.closed_reason(_deadline_job(), CUTOFF, hired=0) == "deadline_passed"


def test_ac2_4_3_a_job_read_at_17_59_utc_on_its_deadline_is_shown_as_open(
    db, api_client, client, clock_at
):
    job = make_published_job(PUBLISHED_AT, title="Last day job", deadline="2026-06-14")
    clock_at(ONE_MINUTE_BEFORE)

    detail = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    listed = api_client.get("/api/v1/public/jobs").json()["results"]
    page = client.get(f"/jobs/{job.id}").content.decode()

    assert (detail["is_open"], detail["closed_reason"]) == (True, None)
    assert [item["id"] for item in listed] == [job.id]
    assert 'data-testid="job-apply-section"' in page


def test_ac2_4_4_job_read_after_cutoff_is_closed_and_not_listed(db, api_client, client, clock_at):
    job = make_published_job(PUBLISHED_AT, title="Expired job", deadline="2026-06-14")
    clock_at(CUTOFF)

    detail = api_client.get(f"/api/v1/public/jobs/{job.id}").json()
    listed = api_client.get("/api/v1/public/jobs").json()
    page = client.get(f"/jobs/{job.id}").content.decode()

    assert (detail["is_open"], detail["closed_reason"]) == (False, "deadline_passed")
    assert listed["count"] == 0
    assert "Expired job" not in client.get("/").content.decode()
    assert "Applications closed on 14 June 2026" in page
    job.refresh_from_db()
    assert job.status == "published"  # nothing changed it; it reads as closed
