"""Invented job data for the tests."""

from datetime import date


def job_payload(**overrides):
    payload = {
        "title": "Backend Developer",
        "description": "Builds and looks after the recruitment API.",
        "department": "Engineering",
        "location": "Dhaka",
        "employment_type": "permanent",
        "salary_min": 60000,
        "salary_max": 90000,
        "openings": 2,
        "deadline": "2026-12-31",
    }
    payload.update(overrides)
    return payload


def make_job(**overrides):
    """Store a job directly: test set-up only, the app itself writes through services."""
    from jobs.models import Job

    fields = job_payload(**overrides)
    if isinstance(fields["deadline"], str):
        fields["deadline"] = date.fromisoformat(fields["deadline"])
    return Job.objects.create(**fields)


def make_published_job(published_at, **overrides):
    """A published job as job seekers would see it; `published_at` sets the list order."""
    return make_job(status="published", published_at=published_at, **overrides)
