"""Load one manager and several salespeople, only when no user exists (BR1.12, R1.3).

Safe to run on every start: when any user already exists the command does nothing,
so a restart never adds or duplicates users. Passwords come from the environment
settings (SEED_MANAGER_PASSWORD, SEED_SALESPERSON_PASSWORD); none are stored in code.
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import AppUser, Role

SEED_SALESPEOPLE = [
    ("salesperson1@example.test", "Fake Salesperson One"),
    ("salesperson2@example.test", "Fake Salesperson Two"),
    ("salesperson3@example.test", "ফেইক বিক্রয়কর্মী তিন"),
]


class Command(BaseCommand):
    help = "Load seed users (one manager, several salespeople) when no user exists."

    def handle(self, *args, **options):
        manager_password = settings.SEED_MANAGER_PASSWORD
        salesperson_password = settings.SEED_SALESPERSON_PASSWORD
        if not manager_password or not salesperson_password:
            raise CommandError(
                "Set SEED_MANAGER_PASSWORD and SEED_SALESPERSON_PASSWORD in the environment."
            )

        with transaction.atomic():
            if AppUser.objects.exists():
                self.stdout.write("Seed skipped: users already exist.")
                return

            manager = AppUser(
                email=settings.SEED_MANAGER_EMAIL,
                role=Role.MANAGER,
                full_name="Fake Manager",
            )
            manager.set_password(manager_password)
            manager.save()

            for email, full_name in SEED_SALESPEOPLE:
                salesperson = AppUser(
                    email=email,
                    role=Role.SALESPERSON,
                    full_name=full_name,
                )
                salesperson.set_password(salesperson_password)
                salesperson.save()

        self.stdout.write(f"Seed loaded: 1 manager and {len(SEED_SALESPEOPLE)} salespeople.")
