"""Interviews: one interview for an application with one interviewer (SRS Interview table).

The database is the final judge of clashes: two exclusion constraints refuse overlapping
half-open ranges [starts_at, ends_at) for the same interviewer and for the same applicant,
counting only Scheduled and Completed interviews, so a cancelled one frees its slot (BR2.1-
BR2.4). The Friday and Saturday rule is a calendar rule and lives in the service.
"""

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeBoundary, RangeOperators
from django.db import models

SCHEDULED = "scheduled"
COMPLETED = "completed"
CANCELLED = "cancelled"
# The statuses that hold their slot; a cancelled interview holds none.
SLOT_HOLDING = [SCHEDULED, COMPLETED]
NOTE_MAX = 1000
REASON_MAX = 500


class TsTzRange(models.Func):
    """PostgreSQL's tstzrange(start, end, '[)'): RangeBoundary() defaults to half-open."""

    function = "TSTZRANGE"
    output_field = DateTimeRangeField()


def _no_clash(field: str, name: str) -> ExclusionConstraint:
    return ExclusionConstraint(
        name=name,
        expressions=[
            (field, RangeOperators.EQUAL),
            (TsTzRange("starts_at", "ends_at", RangeBoundary()), RangeOperators.OVERLAPS),
        ],
        condition=models.Q(status__in=SLOT_HOLDING),
    )


class Interview(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = SCHEDULED, "Scheduled"
        COMPLETED = COMPLETED, "Completed"
        CANCELLED = CANCELLED, "Cancelled"

    # PROTECT: an interview is never deleted, so neither is what it points at (NFR12.16).
    application = models.ForeignKey(
        "applications.Application", on_delete=models.PROTECT, related_name="interviews"
    )
    interviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="interviews"
    )
    # The application's email_key, copied when scheduled, so the applicant clash constraint
    # matches the same person across jobs without a join (SRS). Same length as email_key.
    applicant_key = models.CharField(max_length=512)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=SCHEDULED)
    # Empty ("") until completed or cancelled, as Django keeps text fields.
    note = models.CharField(max_length=NOTE_MAX, blank=True, default="")
    cancel_reason = models.CharField(max_length=REASON_MAX, blank=True, default="")
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ends_at__gt=models.F("starts_at")), name="ends_after_starts"
            ),
            _no_clash("interviewer", "no_interviewer_clash"),
            _no_clash("applicant_key", "no_applicant_clash"),
        ]
        indexes = [
            # The ordered lists: Scheduled soonest first, then the others (NFR9.6).
            models.Index(fields=["status", "starts_at"], name="interview_status_start"),
        ]

    def __str__(self):
        # Ids only: an applicant's name must never end up in a log line.
        return f"Interview {self.pk}"
