"""Invented applications created through ApplyService, then moved along the pipeline
through PipelineService (BR6.1)."""

from datetime import datetime
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile

from applications.models import Application, PipelineEvent
from applications.services import ApplyService, PipelineService
from jobs import selectors as job_selectors

SEED_CVS = Path(__file__).parent / "seed_cvs"
# (job title from jobs/seed.py, full name, email, CV file); every person is invented.
SEED_APPLICATIONS = (
    ("Backend Developer (Python)", "নুসরাত জাহান", "nusrat.seed@example.com", "invented-cv.pdf"),
    ("Backend Developer (Python)", "Arif Hossain", "arif.seed@example.com", "invented-cv.docx"),
    ("Customer Support Lead", "Sadia Rahman", "sadia.seed@example.com", "invented-cv.pdf"),
    ("Customer Support Lead", "Rafiq Islam", "rafiq.seed@example.com", "invented-cv.docx"),
)
# (seeded email, the moves in order as (to_step, reason)); the reasons are invented too.
SEED_MOVES = (
    ("nusrat.seed@example.com", (("screening", ""),)),
    ("arif.seed@example.com", (("screening", ""), ("interview", ""))),
    ("sadia.seed@example.com", (("rejected", "অভিজ্ঞতা এই পদের জন্য যথেষ্ট নয়।"),)),
    ("rafiq.seed@example.com", (("withdrawn", "Accepted another offer."),)),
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


def seed_pipeline(recruiter, now: datetime) -> int:
    """Move the seeded applicants as the seeded recruiter, only when no move exists at all.

    Reaches Screening, Interview, Rejected and Withdrawn; Offer and Hired need the interview
    and offer checks that u5 and u6 add. A seeded applicant who is missing (because the
    applications were not seeded) is skipped. Returns the number of moves made.
    """
    if PipelineEvent.objects.exists():
        return 0
    moved = 0
    for email, moves in SEED_MOVES:
        application = Application.objects.filter(email=email).first()
        if application is None:
            continue
        for to_step, reason in moves:
            application = PipelineService.move(
                application.id, recruiter, now, to_step, reason, application.version
            )
            moved += 1
    return moved
