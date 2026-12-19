"""Load a few made-up sample leads, only when no lead exists (R2.5, S2.5).

Safe to run on every start: when any lead exists the command does nothing. It needs the
seed users, so it runs after `seed_users`. The leads are spread over the salespeople.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import AppUser, Role
from history.models import EventType
from history.services import write_event
from leads.models import Lead

SAMPLE_LEAD_NAMES = [
    "Sample Boutique Dhaka",
    "Sample Sports Club Chattogram",
    "Sample School Uniforms Sylhet",
    "নমুনা ফ্যাশন হাউস",
    "Sample Corporate Gifts Khulna",
    "Sample Cafe Rajshahi",
]


class Command(BaseCommand):
    help = "Load sample leads owned by the seed salespeople when no lead exists."

    def handle(self, *args, **options):
        with transaction.atomic():
            if Lead.objects.exists():
                self.stdout.write("Seed skipped: leads already exist.")
                return

            manager = AppUser.objects.filter(role=Role.MANAGER).first()
            salespeople = list(AppUser.objects.filter(role=Role.SALESPERSON))
            if manager is None or not salespeople:
                self.stdout.write("Seed skipped: run seed_users first.")
                return

            for index, name in enumerate(SAMPLE_LEAD_NAMES):
                owner = salespeople[index % len(salespeople)]
                lead = Lead.objects.create(name=name, owner=owner)
                write_event(lead.pk, manager.pk, EventType.CREATED, {"owner_id": owner.pk})

        self.stdout.write(f"Seed loaded: {len(SAMPLE_LEAD_NAMES)} sample leads.")
