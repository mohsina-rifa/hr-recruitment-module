"""Fixtures for the offer tests: staff clients that must send a CSRF token, the settable clock
and the seed runner (all shared with the interview tests), a clause catalogue in Bangla and
English, an open job with two openings, and an applicant brought to Offer the real way."""

import pytest

from applications.tests.conftest import csrf_client
from interviews.tests.conftest import clock, interviewer_csrf, recruiter_csrf, seed
from offers.tests.support import at_offer, job_with

# Re-exported, so pytest finds the shared fixtures in this folder too.
__all__ = ["clock", "csrf_client", "interviewer_csrf", "recruiter_csrf", "seed"]

# Stored out of position order, so a letter that follows the ids instead of the positions fails.
CATALOGUE = (
    ("permanent", "Probation", "Six months of probation, then a permanent post.", 20),
    ("common", "দায়িত্ব", "আপনি প্রতিষ্ঠানের নিয়ম মেনে দায়িত্ব পালন করবেন।", 20),
    ("contract", "Contract term", "The contract runs for twelve months from the start date.", 10),
    ("common", "Working hours", "Sunday to Thursday, 09:00 to 17:00 Dhaka time.", 10),
    ("permanent", "Provident fund", "অবসর তহবিলে প্রতিষ্ঠান মাসে ১০% জমা দেবে।", 10),
    ("contract", "Renewal", "Renewal is agreed in writing one month before the end.", 20),
)


@pytest.fixture
def catalogue(db):
    """The clause catalogue: two clauses in each group, some in Bangla."""
    from offers.models import Clause

    return [
        Clause.objects.create(group=group, title=title, body=body, position=position)
        for group, title, body, position in CATALOGUE
    ]


@pytest.fixture
def open_job(db, frozen_now):
    """Permanent, 40,000-60,000 BDT, 2 openings, open until 31 December."""
    return job_with(2)


@pytest.fixture
def offer_ready(recruiter, interviewer, catalogue, frozen_now):
    """Bring a new applicant of `job` to Offer: offer_ready(job, full_name=...). The clock is
    the stories' Sunday 14 June 2026, so the offers' expiry dates are still ahead."""

    def bring(job, **fields):
        return at_offer(job, recruiter, interviewer, **fields)

    return bring


@pytest.fixture
def applicant(offer_ready, open_job):
    """An applicant at Offer on the open job, with a Bangla name."""
    return offer_ready(open_job, full_name="নুসরাত জাহান")
