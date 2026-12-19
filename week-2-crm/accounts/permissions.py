"""Role and ownership checks (contract C6; BR1.4, BR1.5).

Every protected route calls these in one fixed order: sign-in (401), role (403), then
ownership (404). The screen never decides access; the server does.
"""

from accounts.models import AppUser, Role
from crm.api_errors import Forbidden, NotFound, Unauthorized


def require_signed_in(user: AppUser | None) -> AppUser:
    if user is None:
        raise Unauthorized()
    return user


def require_role(user: AppUser | None, role: str) -> AppUser:
    """Sign-in check, then role check (401 then 403)."""
    require_signed_in(user)
    if user.role != role:
        raise Forbidden()
    return user


def require_owner(user: AppUser | None, record) -> AppUser:
    """Sign-in check, then ownership check (401 then 404).

    A Manager sees any record. A Salesperson who is not the owner gets 404, so the
    record's existence is not revealed. `record` needs an `owner_id` attribute.
    """
    require_signed_in(user)
    if user.role == Role.MANAGER:
        return user
    if record.owner_id != user.pk:
        raise NotFound()
    return user
