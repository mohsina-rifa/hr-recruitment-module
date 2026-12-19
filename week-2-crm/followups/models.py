"""FollowUp: a Call or Meeting planned on a lead (entities.md, FollowUp).

Starts PLANNED and ends DONE or CANCELLED. The partial unique index on PLANNED rows and the
terminal-row trigger live in migration 0001 (the database refuses what the service also refuses).
"""

from django.db import models
from django.utils import timezone

from accounts.models import AppUser
from leads.models import Lead

NOTE_MAX_LENGTH = 1000


class FollowUpKind(models.TextChoices):
    CALL = "CALL"
    MEETING = "MEETING"


class FollowUpStatus(models.TextChoices):
    PLANNED = "PLANNED"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


class FollowUp(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.PROTECT, related_name="follow_ups")
    owner = models.ForeignKey(AppUser, on_delete=models.PROTECT, related_name="+")
    kind = models.CharField(max_length=8, choices=FollowUpKind.choices)
    status = models.CharField(
        max_length=10, choices=FollowUpStatus.choices, default=FollowUpStatus.PLANNED
    )
    # UTC, whole minute. The Dhaka date and minute are derived from it, never stored separately.
    scheduled_at = models.DateTimeField()
    note = models.TextField(max_length=NOTE_MAX_LENGTH)
    # Empty until the matching action sets it; the API shows an empty value as null.
    outcome = models.TextField(blank=True, default="", max_length=NOTE_MAX_LENGTH)
    reason = models.TextField(blank=True, default="", max_length=NOTE_MAX_LENGTH)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "follow_up"
        ordering = ["scheduled_at", "id"]

    def __str__(self) -> str:
        # The note is never put in a string that could reach a log line.
        return f"FollowUp #{self.pk}"
