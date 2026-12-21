"""Worklist endpoint and its actions (US4.1 to US4.4, NFR tests of nfr-requirements/).

Each endpoint is called once with good input and once with bad input. The Dhaka day is frozen
with monkeypatch, so the groups do not depend on the real clock. Tests are named after the
acceptance criterion or edge case they cover.
"""

import logging
from datetime import UTC, date, datetime, time, timedelta

import pytest
from django.core.management import call_command
from django.db import connection
from django.test.utils import CaptureQueriesContext

from domain_shared.time_core import dhaka_to_utc_minute
from followups import worklist
from followups.models import FollowUp, FollowUpStatus
from history.models import LeadEvent
from leads.models import Lead
from tests.api.conftest import MANAGER_EMAIL, OTHER_SALES_EMAIL, SALES_EMAIL, sign_in

pytestmark = pytest.mark.django_db

TODAY = date(2030, 1, 15)  # the frozen Dhaka calendar date for every test in this file
WORKLIST = "/api/worklist"
BANGLA_NAME = "ক্রেতা প্রতিষ্ঠান"
PRIVATE_NOTE = "Confidential pricing note for the autumn range"


@pytest.fixture(autouse=True)
def frozen_dhaka_day(monkeypatch):
    """The worklist reads the Dhaka date on each request; the tests fix it to TODAY."""
    monkeypatch.setattr(worklist, "dhaka_today", lambda: TODAY)


@pytest.fixture
def manager_client(client, manager):
    sign_in(client, MANAGER_EMAIL)
    return client


@pytest.fixture
def sales_client(client, salesperson):
    sign_in(client, SALES_EMAIL)
    return client


@pytest.fixture
def other_client(client, other_salesperson):
    sign_in(client, OTHER_SALES_EMAIL)
    return client


@pytest.fixture
def lead(salesperson):
    return Lead.objects.create(name="Fake Retail Lead", owner=salesperson)


def at(day: date, hour: int = 9, minute: int = 0):
    """A Dhaka wall-clock time as the stored UTC instant."""
    return dhaka_to_utc_minute(day, time(hour, minute))


def make_row(lead, owner, scheduled_utc, status=FollowUpStatus.PLANNED, note=PRIVATE_NOTE):
    return FollowUp.objects.create(
        lead=lead,
        owner=owner,
        kind="CALL",
        status=status,
        scheduled_at=scheduled_utc,
        note=note,
    )


def get_worklist(client, query=""):
    return client.get(f"{WORKLIST}{query}")


def ids_in(response, group):
    return [row["id"] for row in response.json()[group]["results"]]


# --- Access and paging (BR4.6, BR4.7, S4.1, S4.2) -----------------------------------------


def test_worklist_with_good_input_returns_three_groups(sales_client, lead, salesperson):
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = get_worklist(sales_client)
    assert response.status_code == 200
    body = response.json()
    assert body["dhaka_today"] == "2030-01-15"
    assert set(body) >= {"overdue", "today", "upcoming"}
    assert body["overdue"]["page"] == 1
    assert body["overdue"]["page_size"] == 50


def test_worklist_without_sign_in_gets_401(client):
    assert get_worklist(client).status_code == 401


def test_manager_gets_403_on_the_worklist(manager_client):
    assert get_worklist(manager_client).status_code == 403


@pytest.mark.parametrize("bad_page", ["0", "abc"])
def test_bad_page_value_returns_422_naming_page(sales_client, bad_page):
    response = get_worklist(sales_client, f"?page={bad_page}")
    assert response.status_code == 422
    assert "page" in response.json()["error"]["fields"]


def test_bad_page_value_returns_no_rows(sales_client, lead, salesperson):
    """S4.2: a bad page value returns the 422 error and no worklist rows."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = get_worklist(sales_client, "?page=0")
    assert response.status_code == 422
    assert "overdue" not in response.json()


def test_bad_page_value_runs_no_worklist_query(sales_client, lead, salesperson):
    """S4.2: the page is checked before any query, so no follow_up table read happens on a 422."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    with CaptureQueriesContext(connection) as captured:
        response = get_worklist(sales_client, "?page=0")
    assert response.status_code == 422
    followup_sql = [q["sql"] for q in captured.captured_queries if '"follow_up"' in q["sql"]]
    assert followup_sql == []


def test_another_salespersons_row_is_absent(other_client, lead, salesperson):
    """AC4.1.3 and S4.1: another salesperson's Planned follow-up never appears."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    assert ids_in(get_worklist(other_client), "overdue") == []


# --- Group rules (AC4.1.1 to AC4.2.5) ----------------------------------------------------


def test_planned_yesterday_appears_in_overdue(sales_client, lead, salesperson):
    """AC4.1.1: a Planned follow-up dated yesterday in Dhaka appears in Overdue."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    assert ids_in(get_worklist(sales_client), "overdue") == [row.pk]


def test_done_or_cancelled_yesterday_does_not_appear_in_overdue(sales_client, lead, salesperson):
    """AC4.1.2: a Done or Cancelled follow-up dated yesterday is not listed."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1), 10), FollowUpStatus.DONE)
    make_row(lead, salesperson, at(TODAY - timedelta(days=1), 11), FollowUpStatus.CANCELLED)
    assert ids_in(get_worklist(sales_client), "overdue") == []


def test_cancelled_follow_up_is_listed_in_no_group(sales_client, lead, salesperson):
    """AC3.5.3: a Cancelled follow-up is no longer listed as Overdue, Today or Upcoming."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)), FollowUpStatus.CANCELLED)
    make_row(lead, salesperson, at(TODAY, 14), FollowUpStatus.CANCELLED)
    make_row(lead, salesperson, at(TODAY + timedelta(days=1)), FollowUpStatus.CANCELLED)
    response = get_worklist(sales_client)
    assert response.status_code == 200
    for group in ("overdue", "today", "upcoming"):
        assert ids_in(response, group) == []


def test_empty_overdue_group_returns_an_empty_list(sales_client):
    """AC4.1.4: an empty Overdue group returns an empty results list (the page shows the text)."""
    response = get_worklist(sales_client)
    assert response.status_code == 200
    assert response.json()["overdue"]["results"] == []


def test_overdue_row_can_be_marked_done_through_the_u3_action(sales_client, lead, salesperson):
    """AC4.1.5: an Overdue row offers Done, which calls the U3 service unchanged."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/done", {"outcome": "Agreed a sample"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["status"] == "DONE"


def test_overdue_row_can_be_cancelled_through_the_u3_action(sales_client, lead, salesperson):
    """AC4.1.5: an Overdue row offers Cancel, which calls the U3 service unchanged."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/cancel", {"reason": "Customer moved"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_overdue_row_can_be_rescheduled_to_a_future_time(sales_client, lead, salesperson):
    """AC4.1.5: an Overdue row can be rescheduled to a future time through the U3 action."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": "2035-03-01", "start_time": "10:00"},
        format="json",
    )
    assert response.status_code == 200


def test_reschedule_from_the_worklist_to_a_past_time_names_scheduled_at(
    sales_client, lead, salesperson
):
    """BR4.9: a reschedule from the worklist to a past time is refused, naming scheduled_at."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": "2020-01-01", "start_time": "10:00"},
        format="json",
    )
    assert response.status_code == 422
    assert "scheduled_at" in response.json()["error"]["fields"]


def test_reschedule_from_the_worklist_that_clashes_returns_409(sales_client, lead, salesperson):
    """Functional-design minor 2: a reschedule onto another Planned row's minute is a 409."""
    row = make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    make_row(lead, salesperson, at(date(2035, 3, 1), 10, 0))
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": "2035-03-01", "start_time": "10:00"},
        format="json",
    )
    assert response.status_code == 409


def test_today_row_at_any_hour_appears_in_today(sales_client, lead, salesperson):
    """AC4.2.1: a follow-up dated 15 January appears in Today at any hour."""
    early = make_row(lead, salesperson, at(TODAY, 0, 0))
    late = make_row(lead, salesperson, at(TODAY, 23, 59))
    assert ids_in(get_worklist(sales_client), "today") == [early.pk, late.pk]


def test_next_day_row_appears_in_upcoming_not_today(sales_client, lead, salesperson):
    """AC4.2.2: a follow-up dated 16 January is Upcoming, not Today, on 15 January."""
    row = make_row(lead, salesperson, at(TODAY + timedelta(days=1), 0, 0))
    response = get_worklist(sales_client)
    assert ids_in(response, "upcoming") == [row.pk]
    assert ids_in(response, "today") == []


def test_later_day_row_appears_in_upcoming(sales_client, lead, salesperson):
    """AC4.2.3: a follow-up dated 21 January appears in Upcoming."""
    row = make_row(lead, salesperson, at(TODAY + timedelta(days=6)))
    assert ids_in(get_worklist(sales_client), "upcoming") == [row.pk]


def test_refresh_after_the_dhaka_day_changes_uses_the_new_day(
    sales_client, lead, salesperson, monkeypatch
):
    """AC4.2.4: after midnight in Dhaka, the same row moves from Today to Overdue on refresh."""
    row = make_row(lead, salesperson, at(TODAY, 9, 0))
    assert ids_in(get_worklist(sales_client), "today") == [row.pk]
    monkeypatch.setattr(worklist, "dhaka_today", lambda: TODAY + timedelta(days=1))
    assert ids_in(get_worklist(sales_client), "overdue") == [row.pk]


def test_weekend_row_is_listed_in_its_own_day_group(sales_client, lead, salesperson):
    """AC4.2.5: a weekend follow-up is grouped by its day with no weekend rule applied."""
    weekend = next(
        TODAY + timedelta(days=n)
        for n in range(14)
        if (TODAY + timedelta(days=n)).weekday() in (4, 5)
    )
    row = make_row(lead, salesperson, at(weekend, 11, 0))
    assert row.pk in ids_in(get_worklist(sales_client), "upcoming")


# --- Dhaka time display (AC4.3.1, AC4.3.3, R4.3) ----------------------------------------------


def test_row_shows_its_dhaka_time_for_a_utc_instant(sales_client, lead, salesperson):
    """AC4.3.1: 17:30 UTC on 14 January shows 23:30 on 14 January in Dhaka time."""
    stored = datetime(2030, 1, 14, 17, 30, tzinfo=UTC)
    row = make_row(lead, salesperson, stored)
    entry = get_worklist(sales_client).json()["overdue"]["results"][0]
    assert entry["id"] == row.pk
    assert entry["scheduled_dhaka"] == "2030-01-14 23:30"


def test_stored_time_is_utc(lead, salesperson):
    """AC4.3.3: the follow-up time is stored as a UTC instant."""
    row = make_row(lead, salesperson, at(TODAY, 9, 0))
    row.refresh_from_db()
    assert row.scheduled_at.utcoffset() == timedelta(0)


def test_bangla_lead_name_is_returned_unchanged(sales_client, salesperson):
    """R4.3: a Bangla lead name appears on the worklist unchanged."""
    bangla_lead = Lead.objects.create(name=BANGLA_NAME, owner=salesperson)
    make_row(bangla_lead, salesperson, at(TODAY - timedelta(days=1)))
    entry = get_worklist(sales_client).json()["overdue"]["results"][0]
    assert entry["lead_name"] == BANGLA_NAME


# --- Paging and stable order (AC4.4.1 to AC4.4.5, P4.1, SC4.1) --------------------------------


@pytest.fixture
def one_hundred_twenty_overdue(lead, salesperson):
    base = at(date(2030, 1, 1), 9, 0)
    FollowUp.objects.bulk_create(
        [
            FollowUp(
                lead=lead,
                owner=salesperson,
                kind="CALL",
                status=FollowUpStatus.PLANNED,
                scheduled_at=base + timedelta(minutes=index),
                note=f"Item {index}",
            )
            for index in range(120)
        ]
    )


def test_page_one_of_120_items_shows_50(sales_client, one_hundred_twenty_overdue):
    """AC4.4.1: 120 items, page 1 shows 50."""
    assert len(ids_in(get_worklist(sales_client, "?page=1"), "overdue")) == 50


def test_page_three_of_120_items_shows_20(sales_client, one_hundred_twenty_overdue):
    """AC4.4.2: 120 items, page 3 shows 20."""
    assert len(ids_in(get_worklist(sales_client, "?page=3"), "overdue")) == 20


def test_same_list_opened_twice_has_the_same_order(sales_client, one_hundred_twenty_overdue):
    """AC4.4.3: the order is the same on each request and sorted by scheduled time."""
    first = ids_in(get_worklist(sales_client, "?page=2"), "overdue")
    second = ids_in(get_worklist(sales_client, "?page=2"), "overdue")
    assert first == second
    times = [
        row["scheduled_at"]
        for row in get_worklist(sales_client, "?page=2").json()["overdue"]["results"]
    ]
    assert times == sorted(times)


def test_page_beyond_the_last_returns_an_empty_list(sales_client, one_hundred_twenty_overdue):
    """AC4.4.4: a page past the last returns an empty list, not a crash."""
    response = get_worklist(sales_client, "?page=9")
    assert response.status_code == 200
    assert response.json()["overdue"]["results"] == []


def test_no_page_number_shows_page_one(sales_client, one_hundred_twenty_overdue):
    """AC4.4.5: without a page number, page 1 is shown."""
    body = get_worklist(sales_client).json()
    assert body["overdue"]["page"] == 1
    assert len(body["overdue"]["results"]) == 50


def test_each_group_loads_at_most_one_page_in_a_bounded_number_of_queries(
    sales_client, one_hundred_twenty_overdue, django_assert_max_num_queries
):
    """SC4.1 / NFR7.1: a request runs a fixed number of queries, whatever the row count."""
    with django_assert_max_num_queries(10):
        response = get_worklist(sales_client)
    assert response.status_code == 200


# --- Read only and privacy (BR4.11, S4.3, S4.4, O4.1) -----------------------------------------


def test_opening_the_worklist_writes_no_row_and_no_event(sales_client, lead, salesperson):
    """BR4.11 / S4.3: a GET changes no follow-up and records no history event."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    rows_before = FollowUp.objects.count()
    events_before = LeadEvent.objects.count()
    get_worklist(sales_client)
    assert FollowUp.objects.count() == rows_before
    assert LeadEvent.objects.count() == events_before


def test_worklist_request_log_holds_no_note_or_lead_name(sales_client, lead, salesperson, caplog):
    """O4.1 / S4.4: the request log keeps the method, path, status and time, never the note."""
    make_row(lead, salesperson, at(TODAY - timedelta(days=1)))
    with caplog.at_level(logging.DEBUG):
        get_worklist(sales_client)
    request_records = [r for r in caplog.records if r.name == "crm.request"]
    assert any(
        "method=GET" in r.getMessage()
        and "path=/api/worklist" in r.getMessage()
        and "status=200" in r.getMessage()
        for r in request_records
    )
    assert PRIVATE_NOTE not in caplog.text
    assert lead.name not in caplog.text


def test_same_minute_rows_are_ordered_by_id_in_the_query(salesperson):
    """AC4.4.3 tie-break: the worklist orders by scheduled time then id. The database refuses two
    PLANNED rows for one owner in the same Dhaka minute (partial unique index), so a live tie for
    one worklist cannot be created; this test pins the ORDER BY clause that a tie would use."""
    ordering = worklist._planned_for(salesperson.pk).query.order_by
    assert tuple(ordering) == ("scheduled_at", "id")


def test_no_migration_is_needed_for_the_worklist():
    """R4.5 / NFR5.1: U4 adds no table or index, so makemigrations reports no change."""
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)
