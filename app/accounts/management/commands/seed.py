"""Load invented sample data. Runs only when SEED_ON_START is true; never deletes or
updates anything, so running it on every start is safe (BR1.2)."""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = (
        "Load the invented sample users, jobs, applications, interviews and offers "
        "(only when SEED_ON_START=true)."
    )

    def handle(self, *args, **options):
        if not settings.SEED_ON_START:
            self.stdout.write("Seed skipped: SEED_ON_START is not true.")
            return
        if not settings.SEED_USER_PASSWORD:
            raise CommandError("Set SEED_USER_PASSWORD (see .env.example) before seeding.")

        # Each area's seed is imported here, not at module level, so loading this
        # command never imports the areas in a cycle (R-07).
        from accounts.seed import seed_recruiter, seed_users
        from applications.seed import seed_applications, seed_pipeline
        from core import time as clock
        from interviews.seed import seed_interviews
        from jobs.seed import seed_jobs
        from offers.seed import seed_offers

        now = clock.now_utc()
        with transaction.atomic():
            users = seed_users(settings.SEED_USER_PASSWORD)
            recruiter = seed_recruiter()
            jobs = seed_jobs(recruiter, now)
            # After the jobs, so a fresh database has open jobs to apply to.
            applications = seed_applications(now)
            # After the applications, so there are applicants to move.
            moves = seed_pipeline(recruiter, now)
            # After the moves, so an applicant is at the Interview step.
            interviews = seed_interviews(recruiter, now)
            # After the interviews, so that applicant has a Completed one and may reach Offer.
            offer_moves, offers = seed_offers(recruiter, now)
        self.stdout.write(
            f"Seed done: {users} users, {jobs} jobs, {applications} applications, "
            f"{moves + offer_moves} pipeline moves, {interviews} interviews and "
            f"{_count(offers, 'offer')} added."
        )


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}{'' if number == 1 else 's'}"
