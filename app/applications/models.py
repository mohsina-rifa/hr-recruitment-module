"""Applications: one person's application to one job, with its private CV and a salary snapshot,
and the append-only history of its pipeline moves."""

from django.conf import settings
from django.db import models

from audit.models import AppendOnlyError
from jobs.models import Job


class Application(models.Model):
    class Step(models.TextChoices):
        APPLIED = "applied", "Applied"
        SCREENING = "screening", "Screening"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        HIRED = "hired", "Hired"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    class CvType(models.TextChoices):
        PDF = "pdf", "PDF"
        DOCX = "docx", "DOCX"

    job = models.ForeignKey("jobs.Job", on_delete=models.PROTECT, related_name="applications")
    full_name = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    # Lower-casing can lengthen a few characters (for example "İ"), so the key gets room
    # beyond the 254 allowed for the address as typed.
    email_key = models.CharField(max_length=512)
    # Only the generated name inside the private CV folder; never a URL or the uploaded name.
    cv_file = models.CharField(max_length=100, unique=True)
    cv_original_name = models.CharField(max_length=150)
    cv_type = models.CharField(max_length=4, choices=CvType.choices)
    cv_size = models.PositiveIntegerField()
    snapshot_salary_min = models.PositiveIntegerField()
    snapshot_salary_max = models.PositiveIntegerField()
    snapshot_employment_type = models.CharField(max_length=10, choices=Job.EmploymentType.choices)
    step = models.CharField(max_length=10, choices=Step.choices, default=Step.APPLIED)
    # Set by u4-pipeline-screen when an application is rejected, so the rejection can be
    # undone; empty ("") until then, as Django keeps text fields.
    rejected_from = models.CharField(max_length=10, choices=Step.choices, blank=True, default="")
    version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField()

    class Meta:
        constraints = [
            # For every step, so a Rejected or Withdrawn applicant cannot apply again (BR3.1).
            models.UniqueConstraint(fields=["job", "email_key"], name="one_application_per_person"),
            models.CheckConstraint(
                condition=models.Q(snapshot_salary_min__lte=models.F("snapshot_salary_max")),
                name="application_snapshot_salary_order",
            ),
        ]
        indexes = [
            # u4-pipeline-screen lists a job's applicants in the order they applied.
            models.Index(fields=["job", "created_at"], name="application_job_created"),
            # The applicants list filtered by step without a job, in applied order.
            models.Index(fields=["step", "created_at"], name="application_step_created"),
        ]

    def __str__(self):
        return f"Application {self.pk}"


class AppendOnlyQuerySet(models.QuerySet):
    """Bulk changes would bypass the model's own refusal, so they are refused here too."""

    def update(self, **kwargs):
        raise AppendOnlyError("Pipeline history is never changed.")

    def delete(self):
        raise AppendOnlyError("Pipeline history is never deleted.")


class PipelineEvent(models.Model):
    """One recorded move, written in the move's transaction; never edited or deleted (BR3.1)."""

    # PROTECT, so deleting an application or a recruiter can never cascade into the history.
    application = models.ForeignKey(
        Application, on_delete=models.PROTECT, related_name="pipeline_events"
    )
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    from_step = models.CharField(max_length=10, choices=Application.Step.choices)
    to_step = models.CharField(max_length=10, choices=Application.Step.choices)
    # Empty ("") when no reason was given, as Django keeps text fields.
    reason = models.CharField(max_length=500, blank=True, default="")
    created_at = models.DateTimeField()

    objects = AppendOnlyQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(from_step=models.F("to_step")),
                name="pipeline_event_steps_differ",
            ),
        ]
        indexes = [
            models.Index(fields=["application", "created_at", "id"], name="pipeline_event_history"),
        ]

    def __str__(self):
        return f"{self.from_step} -> {self.to_step} for application {self.application_id}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise AppendOnlyError("Pipeline history is never changed.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise AppendOnlyError("Pipeline history is never deleted.")
