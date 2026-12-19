"""Sample leads (R2.5, S2.5)."""

import pytest
from django.core.management import call_command

from history.models import LeadEvent
from leads.management.commands.seed_leads import SAMPLE_LEAD_NAMES
from leads.models import Lead

pytestmark = pytest.mark.django_db


def test_seed_loads_sample_leads_owned_by_salespeople(manager, salesperson, other_salesperson):
    call_command("seed_leads", verbosity=0)
    assert Lead.objects.count() == len(SAMPLE_LEAD_NAMES)
    assert {lead.owner_id for lead in Lead.objects.all()} == {salesperson.pk, other_salesperson.pk}
    assert LeadEvent.objects.filter(event_type="CREATED").count() == len(SAMPLE_LEAD_NAMES)


def test_seed_adds_nothing_on_a_second_run(manager, salesperson):
    call_command("seed_leads", verbosity=0)
    first = (Lead.objects.count(), LeadEvent.objects.count())
    call_command("seed_leads", verbosity=0)
    assert (Lead.objects.count(), LeadEvent.objects.count()) == first


def test_seed_skips_when_there_are_no_users(db):
    call_command("seed_leads", verbosity=0)
    assert Lead.objects.count() == 0
