"""Applications: one person's application to one job, with its private CV and a salary snapshot."""

from django.db import models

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
        ]

    def __str__(self):
        return f"Application {self.pk}"
