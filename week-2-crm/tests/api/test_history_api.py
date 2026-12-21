"""History endpoints over HTTP (BR5.7 to BR5.10, BR5.14; US5.3, US5.4).

Each endpoint is called once with good input and once with bad input, and the status code and
the body are checked. History rows are written with the ORM here (as the seed does) and, for
AC5.4.5, through the real plan endpoint so the one-event-per-action rule is tested end to end.
"""

from datetime import UTC, datetime, timedelta

import pytest
from rest_framework.test import APIClient

from domain_shared.time_core import dhaka_today
from history.models import EventType, LeadEvent
from leads.models import Lead
from tests.api.conftest import PASSWORD, sign_in

pytestmark = pytest.mark.django_db


def _client_for(user):
    client = APIClient()
    sign_in(client, user.email, PASSWORD)
    return client


@pytest.fixture
def lead(salesperson):
    return Lead.objects.create(name="History lead", owner=salesperson)


@pytest.fixture
def manager_client(manager):
    return _client_for(manager)


@pytest.fixture
def salesperson_client(salesperson):
    return _client_for(salesperson)


@pytest.fixture
def other_client(other_salesperson):
    return _client_for(other_salesperson)


def _event(lead, actor, event_type, detail, occurred_at=None):
    kwargs = {"occurred_at": occurred_at} if occurred_at else {}
    return LeadEvent.objects.create(
        lead=lead, actor=actor, event_type=event_type, detail=detail, **kwargs
    )


def _url(lead):
    return f"/api/leads/{lead.pk}/history"


def test_ac531_the_owner_gets_200_and_the_entries_in_order(
    salesperson_client, salesperson, manager, lead
):
    base = datetime(2030, 1, 15, 4, 0, tzinfo=UTC)
    _event(lead, manager, EventType.CREATED, {"owner_id": salesperson.pk}, base)
    _event(
        lead,
        salesperson,
        EventType.PLANNED,
        {"follow_up_id": 1, "kind": "CALL", "scheduled_at": "2030-01-15 10:00"},
        base + timedelta(hours=1),
    )
    response = salesperson_client.get(_url(lead))
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 50
    assert [entry["event_type"] for entry in body["results"]] == ["CREATED", "PLANNED"]


def test_ac532_each_entry_shows_the_actor_the_dhaka_time_and_the_facts(
    manager_client, salesperson, manager, lead
):
    _event(
        lead,
        manager,
        EventType.CREATED,
        {"owner_id": salesperson.pk},
        datetime(2030, 1, 15, 4, 0, tzinfo=UTC),
    )
    entry = manager_client.get(_url(lead)).json()["results"][0]
    assert entry["actor_name"] == "Fake Manager"
    assert entry["occurred_dhaka"] == "2030-01-15 10:00 Dhaka time"
    assert entry["facts"] == {"owner": "Fake Salesperson One"}


def test_ac415_the_history_time_carries_the_dhaka_time_label(
    manager_client, manager, lead, salesperson
):
    _event(lead, manager, EventType.CREATED, {"owner_id": salesperson.pk})
    entry = manager_client.get(_url(lead)).json()["results"][0]
    assert entry["occurred_dhaka"].endswith(" Dhaka time")


def test_ac533_a_reassignment_entry_shows_the_from_and_to_owner(
    manager_client, manager, salesperson, other_salesperson, lead
):
    _event(
        lead, manager, EventType.REASSIGNED, {"from": salesperson.pk, "to": other_salesperson.pk}
    )
    entry = manager_client.get(_url(lead)).json()["results"][0]
    assert entry["facts"] == {
        "from_owner": "Fake Salesperson One",
        "to_owner": "Fake Salesperson Two",
    }


def test_ac534_a_done_entry_shows_the_outcome_and_a_cancelled_one_the_reason(
    manager_client, salesperson, lead
):
    _event(lead, salesperson, EventType.DONE, {"follow_up_id": 1, "outcome": "Agreed"})
    _event(lead, salesperson, EventType.CANCELLED, {"follow_up_id": 2, "reason": "Client away"})
    results = manager_client.get(_url(lead)).json()["results"]
    assert results[0]["facts"] == {"outcome": "Agreed"}
    assert results[1]["facts"] == {"reason": "Client away"}


def test_ac531_history_is_paged_50_per_page_in_occurred_order(
    manager_client, manager, salesperson, lead
):
    base = datetime(2030, 1, 15, 4, 0, tzinfo=UTC)
    for index in range(120):
        _event(
            lead,
            manager,
            EventType.CREATED,
            {"owner_id": salesperson.pk},
            base + timedelta(minutes=index),
        )
    first = manager_client.get(_url(lead)).json()
    second = manager_client.get(_url(lead), {"page": 2}).json()
    third = manager_client.get(_url(lead), {"page": 3}).json()
    assert len(first["results"]) == 50
    assert len(second["results"]) == 50
    assert len(third["results"]) == 20  # 120 events: 50, 50, then 20 on page 3 (P5.2)
    assert third["page"] == 3
    assert first["results"][0]["occurred_dhaka"] < first["results"][-1]["occurred_dhaka"]
    assert manager_client.get(_url(lead), {"page": 3}).json()["results"] == third["results"]


def test_ac535_another_salesperson_gets_404_for_this_history(other_client, lead):
    response = other_client.get(_url(lead))
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_ac535_a_missing_lead_gives_the_same_404(manager_client):
    response = manager_client.get("/api/leads/999999/history")
    assert response.status_code == 404


def test_ac535_a_non_numeric_lead_id_gives_404(manager_client):
    response = manager_client.get("/api/leads/abc/history")
    assert response.status_code == 404


def test_ac535_a_manager_reads_any_lead_history(manager_client, lead):
    assert manager_client.get(_url(lead)).status_code == 200


@pytest.mark.parametrize("raw", ["0", "abc"])
def test_ac535_a_bad_page_gives_422_naming_page(salesperson_client, lead, raw):
    response = salesperson_client.get(_url(lead), {"page": raw})
    assert response.status_code == 422
    assert set(response.json()["error"]["fields"]) == {"page"}


def test_br57_no_sign_in_gives_401(client, lead):
    response = client.get(_url(lead))
    assert response.status_code == 401


def test_br57_a_missing_lead_is_404_before_the_page_is_checked(manager_client):
    response = manager_client.get("/api/leads/999999/history", {"page": "abc"})
    assert response.status_code == 404


@pytest.mark.parametrize("method", ["put", "patch", "delete"])
def test_ac541_and_ac542_an_edit_or_delete_of_an_entry_gives_405(
    manager_client, manager, salesperson, lead, method
):
    row = _event(lead, manager, EventType.CREATED, {"owner_id": salesperson.pk})
    send = getattr(manager_client, method)
    response = send(f"/api/leads/{lead.pk}/history/{row.pk}", {"x": 1}, format="json")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"
    assert LeadEvent.objects.filter(pk=row.pk).exists()


def test_ac541_a_bad_entry_id_on_edit_also_gives_405_not_a_change(manager_client, lead):
    response = manager_client.put(f"/api/leads/{lead.pk}/history/abc", {"x": 1}, format="json")
    assert response.status_code == 405


def test_ac544_the_history_entry_route_refuses_a_get_too(
    manager_client, manager, salesperson, lead
):
    row = _event(lead, manager, EventType.CREATED, {"owner_id": salesperson.pk})
    response = manager_client.get(f"/api/leads/{lead.pk}/history/{row.pk}")
    assert response.status_code == 405


def test_ac545_planning_a_follow_up_writes_exactly_one_history_event(salesperson_client, lead):
    before = LeadEvent.objects.filter(lead=lead).count()
    day = dhaka_today() + timedelta(days=10)
    response = salesperson_client.post(
        f"/api/leads/{lead.pk}/follow-ups",
        {
            "kind": "CALL",
            "note": "Fake note",
            "scheduled_date": day.isoformat(),
            "start_time": "10:00",
        },
        format="json",
    )
    assert response.status_code == 201
    new_events = LeadEvent.objects.filter(lead=lead).order_by("id")
    assert new_events.count() == before + 1
    assert new_events.last().event_type == EventType.PLANNED


def test_ac545_a_rejected_plan_writes_no_history_event(salesperson_client, lead):
    before = LeadEvent.objects.filter(lead=lead).count()
    response = salesperson_client.post(
        f"/api/leads/{lead.pk}/follow-ups",
        {"kind": "NOPE", "note": "", "scheduled_date": "bad", "start_time": "bad"},
        format="json",
    )
    assert response.status_code == 422
    assert LeadEvent.objects.filter(lead=lead).count() == before


def test_ac511_bangla_facts_are_returned_unchanged(manager_client, manager, salesperson, lead):
    note = "ক্লায়েন্ট রাজি হয়েছেন"
    _event(lead, salesperson, EventType.DONE, {"follow_up_id": 1, "outcome": note})
    entry = manager_client.get(_url(lead)).json()["results"][0]
    assert entry["facts"]["outcome"] == note
