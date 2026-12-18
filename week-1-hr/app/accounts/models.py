"""Staff users: recruiters and interviewers. Job seekers have no account."""

import unicodedata

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower


def normalise_staff_email(email: str) -> str:
    # NFC first so the same address typed with composed or decomposed characters matches (NFR4.1).
    return unicodedata.normalize("NFC", email).strip().lower()


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, username):
        return self.get(email=normalise_staff_email(username))

    def create_user(self, email, password, full_name, role, **extra_fields):
        user = self.model(
            email=normalise_staff_email(email), full_name=full_name, role=role, **extra_fields
        )
        # set_password stores only the slow adaptive hash (BR2.6).
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    class Role(models.TextChoices):
        RECRUITER = "recruiter", "Recruiter"
        INTERVIEWER = "interviewer", "Interviewer"

    email = models.EmailField(max_length=254, unique=True)
    full_name = models.CharField(max_length=200)
    role = models.CharField(max_length=12, choices=Role.choices)
    is_active = models.BooleanField(default=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "role"]

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="user_email_ci"),
            models.CheckConstraint(
                condition=models.Q(role__in=["recruiter", "interviewer"]), name="user_role_valid"
            ),
        ]

    def __str__(self):
        # Ids only: a user's name or email must never end up in a log line.
        return f"User {self.pk}"
