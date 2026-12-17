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


def seed_jobs(recruiter, now: datetime) -> int:
    """Create the seed jobs only when no job exists at all.

    Checking for any job, not for these titles, means a recruiter's edit to a
    seeded job never makes the next start create a duplicate (AC1.1.3).
    """
    if Job.objects.exists():
        return 0
    today = dhaka_date(now)
    for spec in SEED_JOBS:
        data = {key: value for key, value in spec.items() if key != "days_open"}
        data["deadline"] = today + timedelta(days=spec["days_open"])
        job = services.create_job(data=data, now=now)
        services.publish_job(job_id=job.id, actor=recruiter, now=now)
    return len(SEED_JOBS)
