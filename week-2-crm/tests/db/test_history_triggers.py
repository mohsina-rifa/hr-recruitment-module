"""Database rules of U5: lead_event is append-only, and the follow_up guard (BR5.11, BR5.12).

Runs against the real PostgreSQL database (the Compose service) with the migrations applied, so
the triggers are the ones the application runs under. Each refused statement sits in its own
savepoint so the test transaction stays usable for the next check.
"""

from datetime import UTC, datetime

import pytest
from django.db import IntegrityError, connection, transaction

from accounts.models import Role
from followups.models import FollowUp, FollowUpKind, FollowUpStatus
from history.models import EventType, LeadEvent
from leads.models import Lead
from tests.api.conftest import create_user

pytestmark = pytest.mark.django_db

SLOT = datetime(2030, 1, 15, 4, 0, tzinfo=UTC)


@pytest.fixture
def owner(db):
    return create_user("trigger-sales@example.test", Role.SALESPERSON, "Fake Owner")


@pytest.fixture
def other(db):
    return create_user("trigger-other@example.test", Role.SALESPERSON, "Fake Other")


@pytest.fixture
def lead(owner):
    return Lead.objects.create(name="Trigger lead", owner=owner)


@pytest.fixture
def event(lead, owner):
    return LeadEvent.objects.create(
        lead=lead, actor=owner, event_type=EventType.CREATED, detail={"owner_id": owner.pk}
    )


def _planned(lead, owner, scheduled_at=SLOT):
    return FollowUp.objects.create(
        lead=lead,
        owner=owner,
        kind=FollowUpKind.CALL,
        scheduled_at=scheduled_at,
        note="Call back",
    )


def test_ac543_an_update_of_a_history_entry_is_refused_by_the_database(event):
    with pytest.raises(IntegrityError, match="append-only"), transaction.atomic():
        LeadEvent.objects.filter(pk=event.pk).update(event_type=EventType.DONE)


def test_ac544_a_delete_of_a_history_entry_is_refused_by_the_database(event):
    with pytest.raises(IntegrityError, match="append-only"), transaction.atomic():
        LeadEvent.objects.filter(pk=event.pk).delete()


def test_br511_a_truncate_of_the_history_table_is_refused_by_the_statement_trigger(event):
    with pytest.raises(IntegrityError, match="append-only"), transaction.atomic():
        with connection.cursor() as cursor:
            # The fixture's insert leaves deferred foreign-key checks pending, which block TRUNCATE
            # before any trigger runs. Running them now lets the statement trigger be the check.
            cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
            cursor.execute("TRUNCATE TABLE history_leadevent")
    assert LeadEvent.objects.filter(pk=event.pk).exists()


def test_br512_a_change_to_lead_id_on_a_planned_row_is_refused(lead, owner):
    row = _planned(lead, owner)
    other_lead = Lead.objects.create(name="Second lead", owner=owner)
    with pytest.raises(IntegrityError, match="cannot move"), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(lead=other_lead)


def test_br512_a_change_to_completed_at_on_a_done_row_is_refused(lead, owner):
    row = _planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(
        status=FollowUpStatus.DONE,
        outcome="Agreed",
        completed_at=datetime(2030, 1, 14, 9, 0, tzinfo=UTC),
    )
    with pytest.raises(IntegrityError, match="locked"), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(completed_at=datetime(2030, 1, 15, tzinfo=UTC))


def test_br512_a_change_to_completed_at_on_a_cancelled_row_is_refused(lead, owner):
    row = _planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(
        status=FollowUpStatus.CANCELLED,
        reason="Client away",
        completed_at=datetime(2030, 1, 14, 9, 0, tzinfo=UTC),
    )
    with pytest.raises(IntegrityError, match="locked"), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(completed_at=None)


def test_br512_a_normal_done_change_on_a_planned_row_still_works(lead, owner):
    row = _planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(
        status=FollowUpStatus.DONE,
        outcome="Agreed",
        completed_at=datetime(2030, 1, 14, 9, 0, tzinfo=UTC),
    )
    assert FollowUp.objects.get(pk=row.pk).status == FollowUpStatus.DONE


def test_br512_a_planned_row_can_still_be_reassigned_to_another_owner(lead, owner, other):
    row = _planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(owner=other)
    assert FollowUp.objects.get(pk=row.pk).owner_id == other.pk
