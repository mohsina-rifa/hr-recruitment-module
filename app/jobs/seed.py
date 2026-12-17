"""Invented published jobs, one with a Bangla title, created through the job services."""

from datetime import datetime, timedelta

from core.time import dhaka_date
from jobs import services
from jobs.models import Job

SEED_JOBS = (
    {
        "title": "Backend Developer (Python)",
        "description": "Build and look after the services behind our hiring tools.",
        "department": "Engineering",
        "location": "Dhaka",
        "employment_type": "permanent",
        "salary_min": 80000,
        "salary_max": 120000,
        "openings": 2,
        "days_open": 30,
    },
    {
        "title": "মানবসম্পদ সহকারী",
        "description": "নিয়োগ প্রক্রিয়ার কাগজপত্র ও সাক্ষাৎকারের সময়সূচি দেখভাল করবেন।",
        "department": "মানবসম্পদ",
        "location": "চট্টগ্রাম",
        "employment_type": "contract",
        "salary_min": 35000,
        "salary_max": 45000,
        "openings": 1,
        "days_open": 21,
    },
    {
        "title": "Customer Support Lead",
        "description": "Lead a small team that answers customer questions by chat and phone.",
        "department": "Support",
        "location": "Sylhet",
        "employment_type": "permanent",
        "salary_min": 55000,
        "salary_max": 70000,
        "openings": 1,
        "days_open": 14,
    },
)


CLOSED_BY_HAND_JOB = {
    "title": "Office Administrator",
    "description": "Keeps the Dhaka office running: supplies, visitors and meeting rooms.",
    "department": "Administration",
    "location": "Dhaka",
    "employment_type": "permanent",
    "salary_min": 30000,
    "salary_max": 40000,
    "openings": 1,
    "days_open": 20,
}
PAST_DEADLINE_JOB = {
    "title": "Graphic Designer",
    "description": "Designed posters and social media images for the hiring campaign.",
    "department": "Marketing",
    "location": "Khulna",
    "employment_type": "contract",
    "salary_min": 40000,
    "salary_max": 55000,
    "openings": 1,
    "days_open": 7,
}
# The past-deadline job was published this long ago, so its 7-day deadline has passed.
PAST_DEADLINE_PUBLISHED_DAYS_AGO = 30


def _publish_seed_job(spec: dict, recruiter, now: datetime):
    data = {key: value for key, value in spec.items() if key != "days_open"}
    data["deadline"] = dhaka_date(now) + timedelta(days=spec["days_open"])
    job = services.create_job(data=data, now=now)
    return services.publish_job(job_id=job.id, actor=recruiter, now=now)


def seed_jobs(recruiter, now: datetime) -> int:
    """Create the seed jobs only when no job exists at all.

    Checking for any job, not for these titles, means a recruiter's edit to a
    seeded job never makes the next start create a duplicate (AC1.1.3). The same
    run adds one job closed by hand and one whose deadline has passed, both
    through the job services (BR6.1).
    """
    if Job.objects.exists():
        return 0
    for spec in SEED_JOBS:
        _publish_seed_job(spec, recruiter, now)
    closed = _publish_seed_job(CLOSED_BY_HAND_JOB, recruiter, now)
    services.close_job(job_id=closed.id, actor=recruiter, now=now)
    earlier = now - timedelta(days=PAST_DEADLINE_PUBLISHED_DAYS_AGO)
    _publish_seed_job(PAST_DEADLINE_JOB, recruiter, earlier)
    return len(SEED_JOBS) + 2
