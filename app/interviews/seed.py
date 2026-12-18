"""Invented interviews booked and completed through InterviewService (NFR12.17), so the
Interviews page and My interviews have something to show on a fresh database."""

from datetime import date, datetime, time, timedelta

from accounts.models import User, normalise_staff_email
from applications.models import Application
from core.time import DHAKA, WEEKEND, dhaka_date
from interviews.models import Interview
from interviews.services import InterviewService

# The seed applicant that seed_pipeline leaves at the Interview step.
SEED_APPLICANT = "arif.seed@example.com"
# An invented note; no real interview took place.
SEED_NOTE = "উত্তরগুলো পরিষ্কার ছিল। Clear answers on Django and PostgreSQL."
# Seeded interviewers from accounts/seed.py: one for each interview.
UPCOMING_INTERVIEWER = "farhana@acme.example"
EARLIER_INTERVIEWER = "rakib@acme.example"


def _working_day(start: date, step: int) -> date:
    """The first Sunday-to-Thursday date one or more `step` days from `start`."""
    day = start + timedelta(days=step)
    while day.weekday() in WEEKEND:
        day += timedelta(days=step)
    return day


def _ten_to_eleven(day: date) -> dict:
    return {
        "starts_at": datetime.combine(day, time(10), tzinfo=DHAKA).isoformat(),
        "ends_at": datetime.combine(day, time(11), tzinfo=DHAKA).isoformat(),
    }


def _interviewer(email: str) -> User:
    return User.objects.get(email=normalise_staff_email(email))


def seed_interviews(recruiter, now: datetime) -> int:
    """Book one Scheduled and one Completed interview for the seed applicant at Interview,
    only when no interview exists at all, so interviews booked while trying the system never
    lead the next start to add more. A missing applicant (not seeded, or moved on) is skipped.
    Returns the number of interviews added.
    """
    if Interview.objects.exists():
        return 0
    application = Application.objects.filter(email=SEED_APPLICANT, step="interview").first()
    if application is None:
        return 0
    farhana = _interviewer(UPCOMING_INTERVIEWER)
    rakib = _interviewer(EARLIER_INTERVIEWER)
    today = dhaka_date(now)
    upcoming = _ten_to_eleven(_working_day(today, 1))
    InterviewService.schedule(
        recruiter, now, {"application": application.id, "interviewer": farhana.id, **upcoming}
    )
    earlier = _ten_to_eleven(_working_day(today, -1))
    done = InterviewService.schedule(
        recruiter, now, {"application": application.id, "interviewer": rakib.id, **earlier}
    )
    # The earlier interview ended before `now`, so the interviewer can complete it now.
    InterviewService.complete(done.id, rakib, now, {"note": SEED_NOTE})
    return 2
