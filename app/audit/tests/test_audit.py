"""BR5.4 and the AuditEntry rules: append only, field changes only, no personal data."""

import pytest

from audit.models import AppendOnlyError, AuditEntry
from audit.services import record
from jobs.tests.factories import make_job


@pytest.fixture
def entry(recruiter):
    return record(recruiter, "job.published", make_job(), {"status": "published"})


def test_record_stores_the_actor_action_target_and_details(entry, recruiter):
    stored = AuditEntry.objects.get(pk=entry.pk)

    assert (stored.actor, stored.action, stored.target_type) == (recruiter, "job.published", "job")
    assert stored.details == {"status": "published"}
    assert str(stored) == f"job.published job:{stored.target_id}"


def test_record_never_stores_personal_data_in_details(recruiter):
    job = make_job()

    entry = record(
        recruiter,
        "job.published",
        job,
        {"status": "published", "email": "x@acme.example", "full_name": "X", "password": "p"},
    )

    assert entry.details == {"status": "published"}


def test_an_audit_entry_can_never_be_changed(entry):
    entry.action = "job.changed"

    with pytest.raises(AppendOnlyError):
        entry.save()
    assert AuditEntry.objects.get(pk=entry.pk).action == "job.published"


def test_an_audit_entry_can_never_be_deleted(entry):
    with pytest.raises(AppendOnlyError):
        entry.delete()
    assert AuditEntry.objects.filter(pk=entry.pk).exists()


def test_an_automatic_change_may_have_no_actor(db):
    entry = record(None, "job.closed", make_job(), {"status": "closed"})

    assert entry.actor is None
