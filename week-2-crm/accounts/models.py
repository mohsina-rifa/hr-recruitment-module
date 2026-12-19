"""AppUser: the person who signs in. Holds exactly one role (entities.md, AppUser)."""

from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Role(models.TextChoices):
    MANAGER = "MANAGER", "Manager"
    SALESPERSON = "SALESPERSON", "Salesperson"


class AppUser(models.Model):
    email = models.CharField(max_length=254, unique=True)
    password_hash = models.CharField(max_length=128)
    role = models.CharField(max_length=16, choices=Role.choices)
    full_name = models.CharField(max_length=200)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        # Used only in the admin and shell; never written to a log line.
        return f"AppUser #{self.pk}"

    def set_password(self, raw_password: str) -> None:
        """Store the framework salted hash; the plain password is never kept (BR1.2)."""
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.password_hash)

    @property
    def is_manager(self) -> bool:
        return self.role == Role.MANAGER
