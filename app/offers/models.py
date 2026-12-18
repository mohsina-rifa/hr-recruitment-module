"""Offers: the seeded clause catalogue, one offer letter for an application at step Offer, and
the clause text copied into each offer when it is made (SRS Offer, Clause and OfferClause).

The database keeps at most one open offer (Draft, Sent or Accepted) per application with the
`one_open_offer` partial unique index (FR6.7). The opening limit spans several rows, so it is
enforced by the service under the job row lock. Nothing here is ever deleted: the foreign keys
PROTECT what they point at, and only an offer's own clause copies go with it.
"""

from django.conf import settings
from django.db import models

from jobs.models import Job

DRAFT = "draft"
SENT = "sent"
ACCEPTED = "accepted"
DECLINED = "declined"
EXPIRED = "expired"
WITHDRAWN = "withdrawn"
# The statuses that make an offer open: one at a time per application.
OPEN_STATUSES = (DRAFT, SENT, ACCEPTED)
TITLE_MAX = 200
REASON_MAX = 500


class Clause(models.Model):
    class Group(models.TextChoices):
        COMMON = "common", "Common"
        PERMANENT = "permanent", "Permanent"
        CONTRACT = "contract", "Contract"

    group = models.CharField(max_length=10, choices=Group.choices)
    title = models.CharField(max_length=TITLE_MAX)
    body = models.TextField()
    # The print order inside the catalogue.
    position = models.PositiveIntegerField()

    def __str__(self):
        return f"Clause {self.pk}"


class Offer(models.Model):
    class Status(models.TextChoices):
        DRAFT = DRAFT, "Draft"
        SENT = SENT, "Sent"
        ACCEPTED = ACCEPTED, "Accepted"
        DECLINED = DECLINED, "Declined"
        EXPIRED = EXPIRED, "Expired"
        WITHDRAWN = WITHDRAWN, "Withdrawn"

    application = models.ForeignKey(
        "applications.Application", on_delete=models.PROTECT, related_name="offers"
    )
    # BDT, entered by the recruiter inside the job's range when the offer is made; never changed.
    salary = models.IntegerField()
    employment_type = models.CharField(max_length=10, choices=Job.EmploymentType.choices)
    snapshot_differs = models.BooleanField()
    status = models.CharField(max_length=10, choices=Status.choices, default=DRAFT)
    # A Dhaka calendar date; optional until the offer is sent.
    expires_on = models.DateField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="offers_created"
    )
    created_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(salary__gte=0), name="offer_salary_not_negative"
            ),
            models.UniqueConstraint(
                fields=["application"],
                condition=models.Q(status__in=OPEN_STATUSES),
                name="one_open_offer",
            ),
        ]

    def __str__(self):
        # Ids only: an applicant's name or salary must never end up in a log line.
        return f"Offer {self.pk}"


class OfferClause(models.Model):
    """The clause as it was copied into one offer, so a later catalogue edit never changes it."""

    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="clauses")
    clause = models.ForeignKey(Clause, on_delete=models.PROTECT, related_name="copies")
    title = models.CharField(max_length=TITLE_MAX)
    body = models.TextField()
    position = models.PositiveIntegerField()

    def __str__(self):
        return f"Offer clause {self.pk}"
