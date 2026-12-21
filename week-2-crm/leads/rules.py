"""Lead rules on plain values: no database, no network (BR2.3 to BR2.5, BR2.9).

Each function returns an error message, or None when the value is fine. The service turns
the messages into one 422 that names every bad field.
"""

from accounts.models import Role

NAME_MAX_LENGTH = 200
REQUIRED_MESSAGE = "This field is required."


def name_error(value) -> str | None:
    if value is None:
        return REQUIRED_MESSAGE
    if not isinstance(value, str):
        return "Must be text."
    if not value.strip():
        return "Enter a name."
    if len(value) > NAME_MAX_LENGTH:
        return f"Must be at most {NAME_MAX_LENGTH} characters."
    return None


SEARCH_MAX_LENGTH = 200


def search_error(value: str | None) -> str | None:
    """Search text (AC1.5.5, NFR8). Bangla and English are both accepted as written."""
    if value is not None and len(value) > SEARCH_MAX_LENGTH:
        return f"Must be at most {SEARCH_MAX_LENGTH} characters."
    return None


def assignee_error(value) -> str | None:
    """The assignee is sent as a whole number (a user id)."""
    if value is None:
        return REQUIRED_MESSAGE
    if isinstance(value, bool) or not isinstance(value, int):
        return "Must be a whole number."
    return None


def owner_role_error(role: str | None) -> str | None:
    """`role` is None when no such user exists. Only a salesperson can own a lead."""
    if role != Role.SALESPERSON:
        return "Choose a salesperson."
    return None


def same_owner_error(current_owner_id: int, new_owner_id: int) -> str | None:
    if current_owner_id == new_owner_id:
        return "The lead already belongs to this salesperson."
    return None
