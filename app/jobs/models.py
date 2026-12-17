"""Job posts. Whether a job is open to applicants is derived on every read, never stored."""

from django.db import models

from core.time import now_utc


class Job(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"

    class EmploymentType(models.TextChoices):
        PERMANENT = "permanent", "Permanent"
        CONTRACT = "contract", "Contract"

    title = models.CharField(max_length=150)
    description = models.TextField(max_length=10000)
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    employment_type = models.CharField(max_length=10, choices=EmploymentType.choices)
    salary_min = models.PositiveIntegerField(help_text="BDT")
    salary_max = models.PositiveIntegerField(help_text="BDT")
    openings = models.PositiveIntegerField()
    deadline = models.DateField(help_text="Dhaka calendar date; open until 18:00 UTC that day")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=now_utc)
    updated_at = models.DateTimeField(default=now_utc)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(openings__gte=1), name="job_openings_at_least_one"
            ),
            models.CheckConstraint(
                condition=models.Q(salary_min__lte=models.F("salary_max")), name="job_salary_order"
            ),
            models.CheckConstraint(
                condition=models.Q(employment_type__in=["permanent", "contract"]),
                name="job_employment_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["draft", "published", "closed"]),
                name="job_status_valid",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "-published_at", "-id"],
                name="job_public_list",
            ),
            # The public open-job filter (status, deadline today or later) and its
            # newest-first order, served together (NFR8.4).
            models.Index(
                fields=["status", "deadline", "published_at"],
                name="job_open_filter",
            ),
        ]

    def __str__(self):
        return f"Job {self.pk}"
