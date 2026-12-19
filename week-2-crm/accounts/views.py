"""Login and logout (contract C1), plus the login page and the main layout page.

Login order: missing credentials are 401; a malformed field is 422 naming the field;
wrong credentials are 401 with the same message as an unknown email.
"""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.permissions import require_signed_in
from accounts.serializers import (
    ErrorResponseSerializer,
    LoginRequestSerializer,
    LoginResponseSerializer,
)
from accounts.services import (
    credentials_match,
    current_user,
    end_session,
    find_user_by_email,
    start_session,
)
from crm.api_errors import Unauthorized, ValidationFailed

logger = logging.getLogger("accounts.login")

EMAIL_MAX_LENGTH = 254
PASSWORD_MAX_LENGTH = 1024
BAD_CREDENTIALS_MESSAGE = "Email or password is not correct."


@extend_schema(
    request=LoginRequestSerializer,
    responses={
        200: LoginResponseSerializer,
        401: OpenApiResponse(
            ErrorResponseSerializer, description="Missing credentials or wrong email or password."
        ),
        422: OpenApiResponse(
            ErrorResponseSerializer,
            description="A malformed field; the error names each bad field.",
        ),
    },
    auth=[],
)
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    data = request.data
    if not isinstance(data, dict):
        raise ValidationFailed(fields={"request": "Send a JSON object with email and password."})

    email = data.get("email")
    password = data.get("password")

    bad_types = {
        name: "Must be text."
        for name, value in (("email", email), ("password", password))
        if value is not None and not isinstance(value, str)
    }
    email = (email or "").strip() if isinstance(email, str) else email

    if bad_types:
        fields = dict(bad_types)
        if isinstance(email, str) and email and "email" not in fields:
            try:
                validate_email(email)
            except DjangoValidationError:
                fields["email"] = "Enter a valid email address."
        raise ValidationFailed(fields=fields)

    password = password or ""

    if not email or not password:
        logger.info("login outcome=refused reason=missing_credentials")
        raise Unauthorized(BAD_CREDENTIALS_MESSAGE)

    too_long = {}
    if len(email) > EMAIL_MAX_LENGTH:
        too_long["email"] = f"Must be at most {EMAIL_MAX_LENGTH} characters."
    if len(password) > PASSWORD_MAX_LENGTH:
        too_long["password"] = f"Must be at most {PASSWORD_MAX_LENGTH} characters."
    if too_long:
        raise ValidationFailed(fields=too_long)

    try:
        validate_email(email)
    except DjangoValidationError as exc:
        raise ValidationFailed(fields={"email": "Enter a valid email address."}) from exc

    user = find_user_by_email(email)
    if not credentials_match(user, password):
        logger.info("login outcome=refused reason=bad_credentials")
        raise Unauthorized(BAD_CREDENTIALS_MESSAGE)

    start_session(request, user)
    logger.info("login outcome=signed_in user_id=%s", user.pk)
    return Response(
        {"id": user.pk, "full_name": user.full_name, "role": user.role},
        status=status.HTTP_200_OK,
    )


@extend_schema(
    request=None,
    responses={
        204: OpenApiResponse(description="Signed out; the session is ended."),
        401: OpenApiResponse(ErrorResponseSerializer, description="No session."),
        403: OpenApiResponse(
            ErrorResponseSerializer,
            description="CSRF token missing or wrong for a signed-in request.",
        ),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def logout_view(request):
    require_signed_in(request.user)
    end_session(request)
    return Response(status=status.HTTP_204_NO_CONTENT)


@require_GET
def login_page(request):
    if current_user(request) is not None:
        return redirect("home")
    return render(request, "accounts/login.html")


@require_GET
def home_page(request):
    user = current_user(request)
    if user is None:
        return redirect("login")
    return render(request, "home.html", {"user": user})
