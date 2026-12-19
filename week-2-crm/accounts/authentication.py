"""Session authentication for the API (security-design S1.3, S1.5).

A request with no session gets 401 (the WWW-Authenticate header makes DRF answer 401,
not 403). CSRF is checked only for a signed-in request, so a signed-out POST gets 401
before any CSRF check.
"""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import SessionAuthentication

from accounts.services import current_user


class SessionUserAuthentication(SessionAuthentication):
    def authenticate(self, request):
        user = current_user(request._request)
        if user is None:
            return None
        self.enforce_csrf(request)
        return (user, None)

    def authenticate_header(self, request):
        return "Session"


class SessionUserAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = SessionUserAuthentication
    name = "sessionCookie"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}
