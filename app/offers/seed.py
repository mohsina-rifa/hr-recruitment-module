"""The invented clause catalogue, and one offer made the real way (NFR12.17): the seed applicant
with a Completed interview is moved to Offer through PipelineService, then an offer is created
and sent through OfferService, so the Offers panel, the Offers page and a printable letter have
something to show on a fresh database (BR9.4, AC1.1.2).

Moving that applicant away from Interview cancels their upcoming Scheduled interview, as every
move away from Interview does (u5 BR5.2).
"""

from datetime import datetime, timedelta

from applications.models import Application
from applications.services import PipelineService
from core.time import dhaka_date
from offers.models import Clause, Offer
from offers.services import OfferService

# (group, title, body, position); invented wording, some of it in Bangla (BR9.4).
CLAUSES = (
    ("common", "Working hours", "Sunday to Thursday, 09:00 to 17:00 Dhaka time.", 10),
    ("common", "দায়িত্ব", "আপনি প্রতিষ্ঠানের নিয়ম মেনে আপনার পদের দায়িত্ব পালন করবেন।", 20),
    (
        "common",
        "Confidentiality",
        "Company and customer information stays confidential during and after employment.",
        30,
    ),
    ("permanent", "Probation", "Six months of probation, then confirmation in the post.", 10),
    ("permanent", "প্রভিডেন্ট ফান্ড", "প্রতিষ্ঠান প্রতি মাসে মূল বেতনের ১০% প্রভিডেন্ট ফান্ডে জমা দেবে।", 20),
    ("contract", "Contract term", "The contract runs for twelve months from the start date.", 10),
    ("contract", "Renewal", "Renewal is agreed in writing one month before the contract ends.", 20),
)
# The seed applicant that seed_interviews leaves at Interview with a Completed interview.
SEED_APPLICANT = "arif.seed@example.com"
DAYS_TO_ACCEPT = 14


def seed_clauses() -> int:
    """Add the catalogue only when it is empty; answers the number of clauses added."""
    if Clause.objects.exists():
        return 0
    Clause.objects.bulk_create(
        Clause(group=group, title=title, body=body, position=position)
        for group, title, body, position in CLAUSES
    )
    return len(CLAUSES)


def seed_offers(recruiter, now: datetime) -> tuple[int, int]:
    """Add the clause catalogue, then one Sent offer, only when no offer exists at all, so
    offers made while trying the system never lead the next start to add more. A missing
    applicant (not seeded, or moved on) is skipped. Answers (moves, offers) added.
    """
    seed_clauses()
    if Offer.objects.exists():
        return 0, 0
    application = Application.objects.filter(email=SEED_APPLICANT, step="interview").first()
    if application is None:
        return 0, 0
    PipelineService.move(application.id, recruiter, now, "offer", "", application.version)
    expires_on = dhaka_date(now) + timedelta(days=DAYS_TO_ACCEPT)
    # The middle of the job's current range: a recruiter may have edited the range since.
    job = application.job
    salary = (job.salary_min + job.salary_max) // 2
    offer = OfferService.create(
        application.id, recruiter, now, {"salary": salary, "expires_on": expires_on}
    )
    OfferService.send(offer.id, recruiter, now)
    return 1, 1
