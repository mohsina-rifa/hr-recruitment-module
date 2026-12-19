"""Accounts repository and login rule (plan steps 3.1, 3.2, 4.1).

Sessions use the framework session table (django_session). The session holds only the
AppUser id, never the password or the email.
"""

from accounts.models import AppUser

SESSION_USER_KEY = "app_user_id"


def find_user_by_email(email: str) -> AppUser | None:
    return AppUser.objects.filter(email=email.strip()).first()


def credentials_match(user: AppUser | None, raw_password: str) -> bool:
    """The login rule (BR1.1). An unknown email never matches, and neither does a wrong password.

    The caller answers both cases with the same 401 message, so the reply gives no hint
    about which one was wrong (security-design S1.2).
    """
    if user is None:
        return False
    return user.check_password(raw_password)


def start_session(request, user: AppUser) -> None:
    # Rotating the key on login prevents session fixation.
    request.session.cycle_key()
    request.session[SESSION_USER_KEY] = user.pk


def end_session(request) -> None:
    request.session.flush()


def current_user(request) -> AppUser | None:
    user_id = request.session.get(SESSION_USER_KEY)
    if user_id is None:
        return None
    return AppUser.objects.filter(pk=user_id).first()
