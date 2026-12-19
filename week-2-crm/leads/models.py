"""Lead: a sales lead with exactly one owner, a salesperson (entities.md, Lead)."""

from django.db import models
from django.utils import timezone

from accounts.models import AppUser


class Lead(models.Model):
    name = models.CharField(max_length=200)
    # One owner column and no second-owner field (AC2.1.2). The API calls it `assignee`.
    owner = models.ForeignKey(AppUser, on_delete=models.PROTECT, related_name="leads")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        # The name is never put in a string that could reach a log line.
        return f"Lead #{self.pk}"
