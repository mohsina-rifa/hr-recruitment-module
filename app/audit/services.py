"""The one way to write an audit entry; it runs inside the caller's transaction."""

from audit.models import AuditEntry

# Details hold field changes only; these keys are never stored even if a caller passes them.
PERSONAL_KEYS = frozenset({"email", "full_name", "name", "password", "token", "cv"})


def record(actor, action: str, target, details: dict) -> AuditEntry:
    safe_details = {key: value for key, value in details.items() if key not in PERSONAL_KEYS}
    return AuditEntry.objects.create(
        actor=actor,
        action=action,
        target_type=target._meta.model_name,
        target_id=target.pk,
        details=safe_details,
    )
