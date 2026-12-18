"""Sign-in, sign-out and "who am I" for staff (US1.2)."""

import logging

from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import LoginSerializer, SignedInSerializer, UserSerializer
from core.auth import HOME_BY_ROLE
from core.schema import error_responses

logger = logging.getLogger("accounts.auth")

# One message for unknown email, wrong password and inactive user, so a failed
# attempt never tells anyone which part was wrong (BR2.2).
SIGN_IN_FAILED = "The email or password is not correct."


# DRF exempts its views from CSRF and checks it only for signed-in users; the
# anonymous sign-in must still require the token (BR2.3).
@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="auth_login",
        request=LoginSerializer,
        responses={200: SignedInSerializer, **error_responses(401, 403, 422)},
    )
    def post(self, request):
        credentials = LoginSerializer(data=request.data)
        credentials.is_valid(raise_exception=True)
        user = authenticate(
            request,
            username=credentials.validated_data["email"],
            password=credentials.validated_data["password"],
        )
        if user is None:
            logger.info("auth.login_failed")
            raise AuthenticationFailed(SIGN_IN_FAILED)
        login(request, user)
        logger.info("auth.login_succeeded", extra={"user_id": user.pk})
        return Response({**UserSerializer(user).data, "redirect": HOME_BY_ROLE[user.role]})


class LogoutView(APIView):
    @extend_schema(
        operation_id="auth_logout", request=None, responses={204: None, **error_responses(401, 403)}
    )
    def post(self, request):
        user_id = request.user.pk
        logout(request)
        logger.info("auth.logout", extra={"user_id": user_id})
        return Response(status=204)


class MeView(APIView):
    @extend_schema(operation_id="auth_me", responses={200: UserSerializer, **error_responses(401)})
    def get(self, request):
        return Response(UserSerializer(request.user).data)
