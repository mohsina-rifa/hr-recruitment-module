"""Database behaviour of the follow-up table: partial unique index, terminal trigger, Unicode.

Runs against the real PostgreSQL database (the Compose service). Covers BR3.4, BR3.5, BR3.10
and the lock order of lock_planned (BR3.12).
"""

from datetime import UTC, datetime

import pytest
from django.db import IntegrityError, transaction

from accounts.models import Role
from domain_shared.locks import lock_planned
from followups.models import FollowUp, FollowUpKind, FollowUpStatus
from leads.models import Lead
from tests.api.conftest import create_user

pytestmark = pytest.mark.django_db

SLOT = datetime(2030, 1, 15, 4, 0, tzinfo=UTC)  # 10:00 Dhaka


@pytest.fixture
def owner(db):
    return create_user("schema-sales@example.test", Role.SALESPERSON, "Fake Owner")


@pytest.fixture
def lead(owner):
    return Lead.objects.create(name="Schema lead", owner=owner)


def planned(lead, owner, scheduled_at=SLOT, note="Call back", kind=FollowUpKind.CALL):
    return FollowUp.objects.create(
        lead=lead, owner=owner, kind=kind, scheduled_at=scheduled_at, note=note
    )


def test_a_second_planned_row_in_the_same_owner_slot_is_refused(lead, owner):
    planned(lead, owner)
    with pytest.raises(IntegrityError), transaction.atomic():
        planned(lead, owner, kind=FollowUpKind.MEETING)


def test_a_call_and_a_meeting_at_the_same_minute_clash(lead, owner):
    planned(lead, owner, kind=FollowUpKind.CALL)
    with pytest.raises(IntegrityError), transaction.atomic():
        planned(lead, owner, kind=FollowUpKind.MEETING)


def test_a_minute_apart_does_not_clash(lead, owner):
    planned(lead, owner, scheduled_at=SLOT)
    planned(lead, owner, scheduled_at=datetime(2030, 1, 15, 4, 1, tzinfo=UTC))
    assert FollowUp.objects.filter(owner=owner).count() == 2


def test_the_same_slot_is_free_again_once_the_first_row_is_done(lead, owner):
    first = planned(lead, owner)
    FollowUp.objects.filter(pk=first.pk).update(status=FollowUpStatus.DONE, outcome="Agreed")
    planned(lead, owner)
    assert FollowUp.objects.filter(owner=owner, status=FollowUpStatus.PLANNED).count() == 1


def test_a_direct_change_to_a_done_row_is_refused_by_the_trigger(lead, owner):
    row = planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(status=FollowUpStatus.DONE, outcome="Agreed")
    with pytest.raises(IntegrityError), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(note="Changed after done")


def test_a_direct_status_change_of_a_cancelled_row_is_refused_by_the_trigger(lead, owner):
    row = planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(status=FollowUpStatus.CANCELLED, reason="Gone")
    with pytest.raises(IntegrityError), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(status=FollowUpStatus.PLANNED)


def test_the_owner_of_a_done_row_cannot_be_changed_by_the_trigger(lead, owner):
    other = create_user("schema-other@example.test", Role.SALESPERSON, "Fake Other")
    row = planned(lead, owner)
    FollowUp.objects.filter(pk=row.pk).update(status=FollowUpStatus.DONE, outcome="Agreed")
    with pytest.raises(IntegrityError), transaction.atomic():
        FollowUp.objects.filter(pk=row.pk).update(owner=other)


def test_a_bangla_note_is_stored_and_returned_unchanged(lead, owner):
    text = "ক্লায়েন্টের সঙ্গে ফোনে কথা হয়েছে, পরে আবার যোগাযোগ করতে হবে"
    row = planned(lead, owner, note=text)
    assert FollowUp.objects.get(pk=row.pk).note == text


def test_lock_planned_returns_the_owners_planned_rows_in_ascending_id_order(lead, owner):
    later = planned(lead, owner, scheduled_at=datetime(2030, 1, 15, 5, 0, tzinfo=UTC))
    earlier = planned(lead, owner, scheduled_at=SLOT)
    with transaction.atomic():
        rows = lock_planned([owner.pk])
    assert [row.pk for row in rows] == sorted([later.pk, earlier.pk])


def test_lock_planned_skips_done_rows(lead, owner):
    done = planned(lead, owner, scheduled_at=SLOT)
    FollowUp.objects.filter(pk=done.pk).update(status=FollowUpStatus.DONE, outcome="Agreed")
    live = planned(lead, owner, scheduled_at=datetime(2030, 1, 15, 5, 0, tzinfo=UTC))
    with transaction.atomic():
        rows = lock_planned([owner.pk])
    assert [row.pk for row in rows] == [live.pk]
