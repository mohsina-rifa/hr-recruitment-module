"""Lead and event models, queries and lock_lead against the Compose test database."""

from types import SimpleNamespace

import pytest
from django.db import connection, transaction
from django.test.utils import CaptureQueriesContext

from domain_shared.locks import lock_lead
from history.models import EventType, LeadEvent
from history.services import write_event
from leads import queries
from leads.models import Lead

pytestmark = pytest.mark.django_db

BANGLA_NAME = "নমুনা ফ্যাশন হাউস"


def test_a_lead_keeps_exactly_one_owner_in_the_database(salesperson):
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    lead.refresh_from_db()
    assert lead.owner_id == salesperson.pk
    assert lead.created_at is not None


def test_an_event_row_stores_actor_type_detail_and_time(manager, salesperson):
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    with transaction.atomic():
        write_event(lead.pk, manager.pk, EventType.CREATED, {"owner_id": salesperson.pk})
    event = LeadEvent.objects.get(lead=lead)
    assert (event.actor_id, event.event_type) == (manager.pk, "CREATED")
    assert event.detail == {"owner_id": salesperson.pk}
    assert event.occurred_at is not None


def test_a_bangla_name_is_stored_as_entered(salesperson):
    lead = Lead.objects.create(name=BANGLA_NAME, owner=salesperson)
    assert Lead.objects.get(pk=lead.pk).name == BANGLA_NAME


def test_events_are_ordered_by_time_then_id(manager, salesperson):
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    with transaction.atomic():
        first = write_event(lead.pk, manager.pk, EventType.CREATED, {})
        second = write_event(lead.pk, manager.pk, EventType.REASSIGNED, {})
    assert list(lead.events.all()) == [first, second]


def test_write_event_refuses_to_run_outside_a_transaction(manager, salesperson, monkeypatch):
    # Django's test wrapper is itself a transaction, so the connection is replaced for this call.
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    monkeypatch.setattr(
        "history.services.transaction.get_connection",
        lambda: SimpleNamespace(in_atomic_block=False),
    )
    with pytest.raises(RuntimeError):
        write_event(lead.pk, manager.pk, EventType.CREATED, {})
    assert LeadEvent.objects.count() == 0


def test_a_salesperson_query_returns_only_own_leads(manager, salesperson, other_salesperson):
    own = Lead.objects.create(name="Own", owner=salesperson)
    Lead.objects.create(name="Other", owner=other_salesperson)
    assert list(queries.visible_leads(salesperson)) == [own]
    assert queries.visible_leads(manager).count() == 2


def test_a_reassigned_lead_moves_between_the_two_lists(salesperson, other_salesperson):
    lead = Lead.objects.create(name="Moving", owner=salesperson)
    Lead.objects.filter(pk=lead.pk).update(owner=other_salesperson)
    assert list(queries.visible_leads(salesperson)) == []
    assert [item.pk for item in queries.visible_leads(other_salesperson)] == [lead.pk]


def test_lead_lookup_includes_the_owner_name(salesperson):
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    with CaptureQueriesContext(connection) as queries_run:
        found = queries.find_lead(lead.pk)
        assert found.owner.full_name == "Fake Salesperson One"
    assert len(queries_run) == 1


def test_lock_lead_locks_the_row_inside_a_transaction(salesperson):
    lead = Lead.objects.create(name="Acme", owner=salesperson)
    with CaptureQueriesContext(connection) as queries_run:
        lock_lead(lead.pk)
    assert "FOR UPDATE" in queries_run[0]["sql"]


def test_lock_lead_raises_when_the_lead_does_not_exist(db):
    with pytest.raises(Lead.DoesNotExist):
        lock_lead(999999)
