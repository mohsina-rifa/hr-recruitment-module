"""Invented applications at step Applied, created through ApplyService (BR6.1)."""

from datetime import datetime
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile

from applications.models import Application
from applications.services import ApplyService
from jobs import selectors as job_selectors

SEED_CVS = Path(__file__).parent / "seed_cvs"
# (job title from jobs/seed.py, full name, email, CV file); every person is invented.
SEED_APPLICATIONS = (
    ("Backend Developer (Python)", "নুসরাত জাহান", "nusrat.seed@example.com", "invented-cv.pdf"),
    ("Backend Developer (Python)", "Arif Hossain", "arif.seed@example.com", "invented-cv.docx"),
    ("Customer Support Lead", "Sadia Rahman", "sadia.seed@example.com", "invented-cv.pdf"),
)


def seed_applications(now: datetime) -> int:
    """Apply as a few invented people, only when no application exists at all.

    Checking for any application, not for these people, means applications made while
    trying the system never lead the next start to add more; it never updates or deletes.
    A seeded job that is no longer open is skipped, as apply would refuse it.
    """
    if Application.objects.exists():
        return 0
    open_jobs = {job.title: job.id for job in job_selectors.public_jobs(now)}
    added = 0
    for title, full_name, email, cv_name in SEED_APPLICATIONS:
        if title not in open_jobs:
            continue
        cv_file = SimpleUploadedFile(cv_name, (SEED_CVS / cv_name).read_bytes())
        ApplyService.apply(open_jobs[title], full_name, email, cv_file, now)
        added += 1
    return added
