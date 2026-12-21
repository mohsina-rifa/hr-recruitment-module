"""Worklist grouping on plain values: no database, no network (BR4.2, BR4.4).

A follow-up is grouped by its Dhaka calendar day against the current Dhaka date. Overdue is
any earlier Dhaka day, Today is the same day, Upcoming is any later day. Weekends have no rule.
The service filters the database with the same UTC bounds (domain_shared.time_core), and a
unit test keeps the two in step.
"""

from datetime import date

from domain_shared.time_core import dhaka_date_of

OVERDUE = "overdue"
TODAY = "today"
UPCOMING = "upcoming"
GROUPS = (OVERDUE, TODAY, UPCOMING)


def group_for(scheduled_utc, today: date) -> str:
    """The group of one scheduled UTC instant, judged on the given Dhaka date."""
    day = dhaka_date_of(scheduled_utc)
    if day < today:
        return OVERDUE
    if day == today:
        return TODAY
    return UPCOMING
