"""Follow-up endpoints: each endpoint once with good and once with bad input (US3.1 to US3.9).

Check order: sign-in 401, role 403, follow-up or lead 404, then 422 or the lock and 409.
Tests are named after the acceptance criterion or edge case they cover.
"""

import logging
import threading
from datetime import date, time, timedelta

import pytest
from django.db import connection, transaction
from rest_framework.test import APIClient

from accounts.models import Role
from domain_shared.locks import lock_planned
from domain_shared.time_core import dhaka_to_utc_minute
from followups.models import FollowUp, FollowUpStatus
from history.models import LeadEvent
from leads.models import Lead
from tests.api.conftest import (
    MANAGER_EMAIL,
    OTHER_SALES_EMAIL,
    SALES_EMAIL,
    create_user,
    sign_in,
)

pytestmark = pytest.mark.django_db

FUTURE_DATE = "2030-01-15"  # Dhaka calendar date
PAST_DATE = "2020-01-01"
NOTE_TEXT = "Discuss the bulk order for the autumn range"
BANGLA_NOTE = "ক্রেতার সঙ্গে নমুনা নিয়ে কথা বলতে হবে"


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
    return Lead.objects.create(name="Follow-up lead", owner=salesperson)


def plan_body(**overrides):
    body = {"kind": "CALL", "scheduled_date": FUTURE_DATE, "start_time": "10:00", "note": NOTE_TEXT}
    body.update(overrides)
    return body


def make_follow_up(lead, owner, scheduled_date=FUTURE_DATE, start="10:00", status="PLANNED"):
    hour, minute = (int(part) for part in start.split(":"))
    return FollowUp.objects.create(
        lead=lead,
        owner=owner,
        kind="CALL",
        status=status,
        scheduled_at=dhaka_to_utc_minute(date.fromisoformat(scheduled_date), time(hour, minute)),
        note=NOTE_TEXT,
        outcome="Agreed" if status == "DONE" else "",
        reason="Gone" if status == "CANCELLED" else "",
    )


def plan_url(lead):
    return f"/api/leads/{lead.pk}/follow-ups"


def error_of(response):
    return response.json()["error"]


# --- list (AC3.1.x, FR5.1, FR5.2) -------------------------------------------------------


def test_the_owner_sees_the_follow_ups_of_their_lead_in_time_order(sales_client, lead, salesperson):
    make_follow_up(lead, salesperson, start="12:00")
    make_follow_up(lead, salesperson, start="09:00")
    response = sales_client.get(plan_url(lead))
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    assert [row["scheduled_at_dhaka"][-5:] for row in body["results"]] == ["09:00", "12:00"]


def test_a_manager_sees_the_follow_ups_of_any_lead(manager_client, lead, salesperson):
    make_follow_up(lead, salesperson)
    assert manager_client.get(plan_url(lead)).json()["count"] == 1


def test_another_salesperson_gets_404_for_the_follow_ups_of_a_lead(other_client, lead):
    response = other_client.get(plan_url(lead))
    assert response.status_code == 404


def test_listing_follow_ups_without_signing_in_returns_401(client, lead):
    assert client.get(plan_url(lead)).status_code == 401


def test_a_bad_page_returns_422_naming_page(sales_client, lead):
    response = sales_client.get(plan_url(lead), {"page": "abc"})
    assert response.status_code == 422
    assert "page" in error_of(response)["fields"]


# --- plan (US3.1, US3.2, US3.3) ---------------------------------------------------------


def test_a_valid_plan_creates_a_planned_follow_up_with_a_history_event(sales_client, lead):
    response = sales_client.post(plan_url(lead), plan_body(), format="json")
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PLANNED"
    assert body["scheduled_at"] == "2030-01-15T04:00:00Z"
    assert body["scheduled_at_dhaka"] == "2030-01-15 10:00"
    assert LeadEvent.objects.filter(lead=lead, event_type="PLANNED").count() == 1


def test_a_plan_with_a_bangla_note_returns_the_note_unchanged(sales_client, lead):
    response = sales_client.post(plan_url(lead), plan_body(note=BANGLA_NOTE), format="json")
    assert response.status_code == 201
    assert response.json()["note"] == BANGLA_NOTE


def test_a_plan_with_a_blank_note_returns_422_naming_the_note(sales_client, lead):
    response = sales_client.post(plan_url(lead), plan_body(note="   "), format="json")
    assert response.status_code == 422
    assert error_of(response)["fields"] == {"note": "Enter a note."}
    assert FollowUp.objects.count() == 0


def test_a_plan_with_a_bad_kind_and_a_bad_date_names_both_fields(sales_client, lead):
    response = sales_client.post(
        plan_url(lead), plan_body(kind="EMAIL", scheduled_date="soon"), format="json"
    )
    assert response.status_code == 422
    assert set(error_of(response)["fields"]) == {"kind", "scheduled_date"}


def test_a_plan_in_the_past_returns_422_naming_scheduled_at(sales_client, lead):
    response = sales_client.post(plan_url(lead), plan_body(scheduled_date=PAST_DATE), format="json")
    assert response.status_code == 422
    assert "scheduled_at" in error_of(response)["fields"]
    assert FollowUp.objects.count() == 0


def test_a_manager_planning_a_follow_up_gets_403(manager_client, lead):
    response = manager_client.post(plan_url(lead), plan_body(), format="json")
    assert response.status_code == 403
    assert FollowUp.objects.count() == 0


def test_another_salesperson_planning_on_this_lead_gets_404(other_client, lead):
    response = other_client.post(plan_url(lead), plan_body(), format="json")
    assert response.status_code == 404
    assert FollowUp.objects.count() == 0


def test_planning_without_signing_in_returns_401(client, lead):
    assert client.post(plan_url(lead), plan_body(), format="json").status_code == 401


def test_a_clash_with_the_owners_planned_follow_up_returns_409_naming_it(
    sales_client, lead, salesperson
):
    existing = make_follow_up(lead, salesperson)
    response = sales_client.post(plan_url(lead), plan_body(), format="json")
    assert response.status_code == 409
    conflicts = error_of(response)["conflicts"]
    assert conflicts == [
        {"follow_up_id": existing.pk, "scheduled_at": existing.scheduled_at.isoformat()}
    ]
    assert "owner_id" not in conflicts[0]


def test_a_minute_apart_from_the_existing_follow_up_is_not_a_clash(sales_client, lead, salesperson):
    make_follow_up(lead, salesperson, start="10:00")
    response = sales_client.post(plan_url(lead), plan_body(start_time="10:01"), format="json")
    assert response.status_code == 201


def test_a_signed_in_post_without_the_csrf_token_is_refused(csrf_client, salesperson, lead):
    sign_in(csrf_client, SALES_EMAIL)
    response = csrf_client.post(plan_url(lead), plan_body(), format="json")
    assert response.status_code == 403
    assert FollowUp.objects.count() == 0


def test_the_follow_up_note_is_not_written_to_the_logs(sales_client, lead, caplog):
    caplog.set_level(logging.DEBUG)
    sales_client.post(plan_url(lead), plan_body(note="Secret pricing note"), format="json")
    assert "Secret pricing note" not in caplog.text


# --- done (US3.4) and cancel (US3.5) ----------------------------------------------------


def test_marking_done_stores_the_outcome_and_completion_time(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/done", {"outcome": "Agreed"}, format="json"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "DONE"
    assert body["outcome"] == "Agreed"
    assert body["completed_at"] is not None
    assert LeadEvent.objects.filter(lead=lead, event_type="DONE").count() == 1


def test_done_with_an_empty_outcome_returns_422_naming_outcome(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(f"/api/follow-ups/{row.pk}/done", {"outcome": ""}, format="json")
    assert response.status_code == 422
    assert "outcome" in error_of(response)["fields"]
    assert FollowUp.objects.get(pk=row.pk).status == FollowUpStatus.PLANNED


def test_a_manager_marking_done_gets_403(manager_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = manager_client.post(
        f"/api/follow-ups/{row.pk}/done", {"outcome": "x"}, format="json"
    )
    assert response.status_code == 403


def test_another_salesperson_marking_done_gets_404(other_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = other_client.post(f"/api/follow-ups/{row.pk}/done", {"outcome": "x"}, format="json")
    assert response.status_code == 404


def test_cancelling_stores_the_reason_and_completion_time(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/cancel", {"reason": "Lost interest"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    assert LeadEvent.objects.filter(lead=lead, event_type="CANCELLED").count() == 1


def test_cancel_with_an_empty_reason_returns_422_naming_reason(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(f"/api/follow-ups/{row.pk}/cancel", {"reason": " "}, format="json")
    assert response.status_code == 422
    assert "reason" in error_of(response)["fields"]


def test_a_manager_cancelling_gets_403(manager_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = manager_client.post(
        f"/api/follow-ups/{row.pk}/cancel", {"reason": "x"}, format="json"
    )
    assert response.status_code == 403


def test_another_salesperson_cancelling_gets_404(other_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = other_client.post(f"/api/follow-ups/{row.pk}/cancel", {"reason": "x"}, format="json")
    assert response.status_code == 404


@pytest.mark.parametrize("action,body", [("done", {"outcome": "x"}), ("cancel", {"reason": "x"})])
def test_a_terminal_follow_up_returns_409_on_done_and_cancel_and_changes_nothing(
    sales_client, lead, salesperson, action, body
):
    row = make_follow_up(lead, salesperson, status="DONE")
    response = sales_client.post(f"/api/follow-ups/{row.pk}/{action}", body, format="json")
    assert response.status_code == 409
    row.refresh_from_db()
    assert row.status == "DONE"
    assert row.outcome == "Agreed"


# --- reschedule (US3.7) -----------------------------------------------------------------


def test_rescheduling_moves_the_follow_up_and_writes_old_and_new_times(
    sales_client, lead, salesperson
):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": FUTURE_DATE, "start_time": "11:30"},
        format="json",
    )
    assert response.status_code == 200
    assert response.json()["scheduled_at_dhaka"] == "2030-01-15 11:30"
    event = LeadEvent.objects.get(lead=lead, event_type="RESCHEDULED")
    assert event.detail["from"] == "2030-01-15 10:00"
    assert event.detail["to"] == "2030-01-15 11:30"


def test_rescheduling_to_a_past_time_returns_422_naming_scheduled_at(
    sales_client, lead, salesperson
):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": PAST_DATE, "start_time": "10:00"},
        format="json",
    )
    assert response.status_code == 422
    assert "scheduled_at" in error_of(response)["fields"]


def test_rescheduling_onto_another_planned_follow_up_returns_409(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson, start="10:00")
    other = make_follow_up(lead, salesperson, start="11:00")
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": FUTURE_DATE, "start_time": "11:00"},
        format="json",
    )
    assert response.status_code == 409
    assert error_of(response)["conflicts"][0]["follow_up_id"] == other.pk


def test_rescheduling_to_its_own_time_is_not_a_clash_with_itself(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson, start="10:00")
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": FUTURE_DATE, "start_time": "10:00"},
        format="json",
    )
    assert response.status_code == 200


def test_rescheduling_a_done_follow_up_returns_409(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson, status="DONE")
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": FUTURE_DATE, "start_time": "12:00"},
        format="json",
    )
    assert response.status_code == 409


def test_rescheduling_with_a_bad_date_returns_422_naming_the_date(sales_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = sales_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": "later", "start_time": "12:00"},
        format="json",
    )
    assert response.status_code == 422
    assert "scheduled_date" in error_of(response)["fields"]


def test_a_manager_rescheduling_gets_403(manager_client, lead, salesperson):
    row = make_follow_up(lead, salesperson)
    response = manager_client.post(
        f"/api/follow-ups/{row.pk}/reschedule",
        {"scheduled_date": FUTURE_DATE, "start_time": "12:00"},
        format="json",
    )
    assert response.status_code == 403


# --- reassignment moves Planned rows (US3.8, US3.9) -------------------------------------


def reassign(client, lead, assignee):
    return client.post(f"/api/leads/{lead.pk}/reassign", {"assignee": assignee.pk}, format="json")


def test_reassignment_moves_the_planned_follow_ups_and_keeps_done_ones_with_the_old_owner(
    manager_client, lead, salesperson, other_salesperson
):
    planned_row = make_follow_up(lead, salesperson, start="10:00")
    done_row = make_follow_up(lead, salesperson, start="09:00", status="DONE")
    cancelled_row = make_follow_up(lead, salesperson, start="08:00", status="CANCELLED")
    response = reassign(manager_client, lead, other_salesperson)
    assert response.status_code == 200
    planned_row.refresh_from_db()
    done_row.refresh_from_db()
    cancelled_row.refresh_from_db()
    assert planned_row.owner_id == other_salesperson.pk
    assert done_row.owner_id == salesperson.pk
    assert cancelled_row.owner_id == salesperson.pk


def test_reassignment_with_a_clash_returns_409_naming_every_clash_and_moves_nothing(
    manager_client, lead, salesperson, other_salesperson
):
    other_lead = Lead.objects.create(name="Receiving lead", owner=other_salesperson)
    moving_a = make_follow_up(lead, salesperson, start="10:00")
    moving_b = make_follow_up(lead, salesperson, start="11:00")
    clash_a = make_follow_up(other_lead, other_salesperson, start="10:00")
    clash_b = make_follow_up(other_lead, other_salesperson, start="11:00")

    response = reassign(manager_client, lead, other_salesperson)

    assert response.status_code == 409
    conflicts = error_of(response)["conflicts"]
    assert {entry["follow_up_id"] for entry in conflicts} == {clash_a.pk, clash_b.pk}
    assert all(entry["owner_id"] == other_salesperson.pk for entry in conflicts)
    lead.refresh_from_db()
    assert lead.owner_id == salesperson.pk
    moving_a.refresh_from_db()
    moving_b.refresh_from_db()
    assert moving_a.owner_id == salesperson.pk
    assert moving_b.owner_id == salesperson.pk
    assert not LeadEvent.objects.filter(lead=lead, event_type="REASSIGNED").exists()


def test_a_manager_reassigning_a_lead_with_no_planned_follow_ups_still_works(
    manager_client, lead, salesperson, other_salesperson
):
    make_follow_up(lead, salesperson, status="CANCELLED")
    response = reassign(manager_client, lead, other_salesperson)
    assert response.status_code == 200


# --- concurrency (R3.2, SC3.2) ----------------------------------------------------------


@pytest.mark.django_db(transaction=True)
def test_two_concurrent_plans_for_one_slot_give_one_201_and_one_409(salesperson, lead):
    barrier = threading.Barrier(2)
    statuses = []

    def attempt():
        client = APIClient()
        sign_in(client, SALES_EMAIL)
        barrier.wait()
        response = client.post(plan_url(lead), plan_body(), format="json")
        statuses.append(response.status_code)
        connection.close()

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(statuses) == [201, 409]
    assert FollowUp.objects.filter(owner=salesperson, status="PLANNED").count() == 1


@pytest.mark.django_db(transaction=True)
def test_a_lock_held_for_owner_a_does_not_block_a_plan_for_owner_b(salesperson, other_salesperson):
    # SC3.2, deterministic: owner A's Planned row stays locked until B's plan has returned.
    # No sleeps: the holder signals once it holds the lock, and B's plan runs under a 2 s lock
    # timeout, so a plan that waited on A would fail here instead of hanging.
    lead_a = Lead.objects.create(name="Owner A lead", owner=salesperson)
    lead_b = Lead.objects.create(name="Owner B lead", owner=other_salesperson)
    make_follow_up(lead_a, salesperson, start="10:00")
    holding = threading.Event()
    release = threading.Event()

    def hold_owner_a():
        try:
            with transaction.atomic():
                lock_planned([salesperson.pk])
                holding.set()
                release.wait(timeout=30)
        finally:
            connection.close()

    holder = threading.Thread(target=hold_owner_a)
    holder.start()
    try:
        assert holding.wait(timeout=10), "the holder never took owner A's lock"
        client = APIClient()
        sign_in(client, OTHER_SALES_EMAIL)
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET LOCAL lock_timeout = '2s'")
            response = client.post(plan_url(lead_b), plan_body(), format="json")
        assert response.status_code == 201
    finally:
        release.set()
        holder.join()


@pytest.mark.django_db(transaction=True)
def test_two_concurrent_clashing_reassignments_give_one_200_and_one_409(
    manager, salesperson, other_salesperson
):
    # AC3.8.4: lead 1 (owner A) and lead 2 (owner C) each have a Planned row at 10:00 and are
    # both reassigned to owner B at once. One succeeds; the other gets 409 and moves nothing.
    third = create_user("sales3@example.test", Role.SALESPERSON, "Fake Salesperson Three")
    lead_a = Lead.objects.create(name="Reassign lead one", owner=salesperson)
    lead_c = Lead.objects.create(name="Reassign lead two", owner=third)
    make_follow_up(lead_a, salesperson, start="10:00")
    make_follow_up(lead_c, third, start="10:00")
    barrier = threading.Barrier(2)
    statuses = []

    def attempt(lead):
        client = APIClient()
        sign_in(client, MANAGER_EMAIL)
        barrier.wait()
        response = reassign(client, lead, other_salesperson)
        statuses.append(response.status_code)
        connection.close()

    threads = [threading.Thread(target=attempt, args=(lead,)) for lead in (lead_a, lead_c)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(statuses) == [200, 409]
    winner, loser = (
        (lead_a, lead_c)
        if Lead.objects.get(pk=lead_a.pk).owner_id == other_salesperson.pk
        else (lead_c, lead_a)
    )
    assert Lead.objects.get(pk=winner.pk).owner_id == other_salesperson.pk
    assert Lead.objects.get(pk=loser.pk).owner_id != other_salesperson.pk
    loser_row = FollowUp.objects.get(lead=loser)
    assert loser_row.owner_id != other_salesperson.pk
    assert FollowUp.objects.filter(owner=other_salesperson, status="PLANNED").count() == 1


# --- owner name and the owner at completion (AC3.9.4, AC3.9.5, BR3.13, BR3.14) ----------


def test_a_done_follow_up_shows_the_original_owners_name_after_a_reassignment(
    manager_client, lead, salesperson, other_salesperson
):
    done_row = make_follow_up(lead, salesperson, start="09:00", status="DONE")
    assert reassign(manager_client, lead, other_salesperson).status_code == 200
    rows = manager_client.get(plan_url(lead)).json()["results"]
    shown = next(row for row in rows if row["id"] == done_row.pk)
    assert shown["owner_id"] == salesperson.pk
    assert shown["owner_name"] == salesperson.full_name
    html = manager_client.get(f"/leads/{lead.pk}/").content.decode()
    assert 'data-testid="follow-up-owner">Fake Salesperson One</span>' in html


def test_a_planned_follow_up_moved_by_a_reassignment_is_done_under_the_new_owner(
    manager_client, lead, salesperson, other_salesperson
):
    row = make_follow_up(lead, salesperson)
    assert reassign(manager_client, lead, other_salesperson).status_code == 200
    # A separate client: the shared `client` fixture holds one session (the manager's is lost).
    new_owner_client = APIClient()
    sign_in(new_owner_client, OTHER_SALES_EMAIL)
    response = new_owner_client.post(
        f"/api/follow-ups/{row.pk}/done", {"outcome": "Agreed"}, format="json"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "DONE"
    assert body["owner_id"] == other_salesperson.pk
    assert body["owner_name"] == other_salesperson.full_name
    event = LeadEvent.objects.get(lead=lead, event_type="DONE")
    assert event.actor_id == other_salesperson.pk


# --- lead page (US3.1, US3.4) -----------------------------------------------------------


def test_the_owner_sees_the_plan_form_and_a_manager_sees_no_plan_control(
    client, manager, salesperson, lead
):
    make_follow_up(lead, salesperson)
    sign_in(client, SALES_EMAIL)
    owner_html = client.get(f"/leads/{lead.pk}/").content.decode()
    assert 'data-testid="follow-up-plan-form"' in owner_html
    assert 'data-testid="follow-up-done"' in owner_html

    manager_client = APIClient()
    sign_in(manager_client, MANAGER_EMAIL)
    manager_html = manager_client.get(f"/leads/{lead.pk}/").content.decode()
    assert 'data-testid="follow-up-row"' in manager_html
    assert 'data-testid="follow-up-plan-form"' not in manager_html
    assert 'data-testid="follow-up-done"' not in manager_html


def test_with_120_follow_ups_page_1_has_50_and_page_3_has_20_in_scheduled_order(
    sales_client, lead, salesperson
):
    # P3.1: one bulk insert of 120 Planned rows, one minute apart, all in the future.
    start = dhaka_to_utc_minute(date.fromisoformat(FUTURE_DATE), time(0, 0))
    FollowUp.objects.bulk_create(
        [
            FollowUp(
                lead=lead,
                owner=salesperson,
                kind="CALL",
                scheduled_at=start + timedelta(minutes=n),
                note=f"Follow-up {n}",
            )
            for n in range(120)
        ]
    )
    url = plan_url(lead)
    first = sales_client.get(url, {"page": 1}).json()
    third = sales_client.get(url, {"page": 3}).json()
    assert first["count"] == 120
    assert len(first["results"]) == 50
    assert len(third["results"]) == 20
    scheduled = [row["scheduled_at"] for row in first["results"] + third["results"]]
    assert scheduled == sorted(scheduled)


@pytest.mark.parametrize("terminal_status", ["DONE", "CANCELLED"])
def test_a_done_or_cancelled_follow_up_offers_no_correction_action(
    sales_client, lead, salesperson, terminal_status
):
    """AC3.6.5: no correction action is offered on a Done or Cancelled follow-up."""
    row = make_follow_up(lead, salesperson, status=terminal_status)
    # No edit route exists for a follow-up: changing it by any verb is refused as unknown.
    for method in (sales_client.put, sales_client.patch, sales_client.delete):
        response = method(f"/api/follow-ups/{row.pk}", {"note": "Corrected"}, format="json")
        assert response.status_code == 404
    # The lead page shows no correction control for the row.
    page = sales_client.get(f"/leads/{lead.pk}/")
    assert page.status_code == 200
    html = page.content.decode().lower()
    assert "correct" not in html
    assert "edit" not in html
    row.refresh_from_db()
    assert row.status == terminal_status
    assert row.note != "Corrected"
