"""Session sign-in for the API, role checks, and the guard for staff pages."""

from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission

from core.errors import CSRF_MESSAGE, CsrfFailed

RECRUITER = "recruiter"
INTERVIEWER = "interviewer"
HOME_BY_ROLE = {RECRUITER: "/recruiter/", INTERVIEWER: "/my/interviews"}


class SessionAuth(SessionAuthentication):
    """DRF session authentication that answers 401, not 403, when nobody is signed in.

    DRF turns "not signed in" into 403 when the authenticator offers no
    WWW-Authenticate value; naming one keeps 401 for that case and 403 for the
    wrong role (SRS Authentication and Authorisation).
    """

    def authenticate_header(self, request):
        return "Session"

    def enforce_csrf(self, request):
        view = (getattr(request, "parser_context", None) or {}).get("view")
        if getattr(view, "csrf_after_role", False):
            # Checked by the CsrfChecked permission, after the role (see RoleBeforeCsrf).
            return
        self.check_csrf(request)

    def check_csrf(self, request):
        try:
            super().enforce_csrf(request)
        except exceptions.PermissionDenied as exc:
            raise CsrfFailed(CSRF_MESSAGE) from exc


def has_role(user, role: str) -> bool:
    return bool(user and user.is_authenticated and getattr(user, "role", None) == role)


class IsRecruiter(BasePermission):
    def has_permission(self, request, view):
        return has_role(request.user, RECRUITER)


class IsInterviewer(BasePermission):
    def has_permission(self, request, view):
        return has_role(request.user, INTERVIEWER)


class CsrfChecked(BasePermission):
    def has_permission(self, request, view):
        SessionAuth().check_csrf(request)
        return True


class RoleBeforeCsrf:
    """View mixin for recruiter writes checked in the order 401, 403 role, 403 csrf_failed.

    Session authentication normally checks CSRF while signing the user in, so an
    interviewer without a token would get csrf_failed instead of forbidden (BR5.5).
    `csrf_after_role` moves that check to `CsrfChecked`, after `IsRecruiter`; the two
    are only ever set together here, so no view can skip the check.
    """

    csrf_after_role = True
    permission_classes = [IsRecruiter, CsrfChecked]


def refusal_result(exc: Exception) -> str:
    if isinstance(exc, CsrfFailed):
        return "csrf_failed"
    return "not_authenticated" if isinstance(exc, exceptions.NotAuthenticated) else "forbidden"


class RefusalLogged:
    """View mixin: a write refused before the service runs (401, 403, csrf_failed) is logged
    under the service's own event, so every outcome of a write has one line (NFR6.11).

    Each area's subclass says how to log: its own logger and the ids it knows.
    """

    log_events: dict[str, str] = {}

    def log_refusal(self, event: str, result: str, request) -> None:
        raise NotImplementedError

    def check_permissions(self, request):
        try:
            super().check_permissions(request)
        except (exceptions.NotAuthenticated, exceptions.PermissionDenied) as exc:
            event = self.log_events.get(request.method)
            if event is not None:
                self.log_refusal(event, refusal_result(exc), request)
            raise


def staff_page_required(role: str):
    """Page guard: signed-out visitors go to /login, the other role gets 403."""

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not has_role(request.user, role):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
