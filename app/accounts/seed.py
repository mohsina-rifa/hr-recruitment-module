"""Invented staff users for trying the system locally. Nothing here is a real person."""

from accounts.models import User, normalise_staff_email

SEED_USERS = (
    ("tanvir@acme.example", "Tanvir Ahmed", User.Role.RECRUITER),
    ("farhana@acme.example", "Farhana Islam", User.Role.INTERVIEWER),
    ("rakib@acme.example", "রাকিব হাসান", User.Role.INTERVIEWER),
)


def seed_users(password: str) -> int:
    """Create each seed user whose email is absent; existing users are never changed."""
    created = 0
    for email, full_name, role in SEED_USERS:
        if User.objects.filter(email=normalise_staff_email(email)).exists():
            continue
        User.objects.create_user(email=email, password=password, full_name=full_name, role=role)
        created += 1
    return created


def seed_recruiter() -> User:
    return User.objects.get(email=normalise_staff_email(SEED_USERS[0][0]))
