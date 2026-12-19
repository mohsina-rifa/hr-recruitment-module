"""LeadEvent: one entry of a lead's history (entities.md, LeadEvent).

The application only inserts rows. The database rule that refuses update and delete is U5.
"""

from django.db import models
from django.utils import timezone

from accounts.models import AppUser
from leads.models import Lead


class EventType(models.TextChoices):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    RESCHEDULED = "RESCHEDULED"
    DONE = "DONE"
    CANCELLED = "CANCELLED"
    REASSIGNED = "REASSIGNED"


class LeadEvent(models.Model):
    lead = models.ForeignKey(Lead, on_delete=models.PROTECT, related_name="events")
    actor = models.ForeignKey(AppUser, on_delete=models.PROTECT, related_name="+")
    event_type = models.CharField(max_length=16, choices=EventType.choices)
    detail = models.JSONField(default=dict)
    occurred_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["occurred_at", "id"]

    def __str__(self) -> str:
        return f"LeadEvent #{self.pk}"
