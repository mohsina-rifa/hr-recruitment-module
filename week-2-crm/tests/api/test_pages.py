"""Login page and main layout: routing, and Bangla names shown unchanged (US1.5)."""

import pytest

from accounts.models import AppUser
from tests.api.conftest import SALES_EMAIL, sign_in

pytestmark = pytest.mark.django_db

BANGLA_NAME = "ফেইক বিক্রয়কর্মী তিন"


def test_home_redirects_to_login_when_signed_out(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response["Location"] == "/login/"


def test_login_page_renders_with_labels(client):
    response = client.get("/login/")
    assert response.status_code == 200
    assert b'for="email"' in response.content
    assert b'for="password"' in response.content


def test_login_page_redirects_home_when_signed_in(client, salesperson):
    sign_in(client, SALES_EMAIL)
    assert client.get("/login/")["Location"] == "/"


def test_bangla_name_shown_unchanged(client, salesperson):
    AppUser.objects.filter(pk=salesperson.pk).update(full_name=BANGLA_NAME)
    sign_in(client, SALES_EMAIL)
    response = client.get("/")
    assert response.status_code == 200
    assert BANGLA_NAME in response.content.decode("utf-8")


def test_security_headers_set_on_pages(client):
    response = client.get("/login/")
    assert "default-src 'self'" in response["Content-Security-Policy"]
    assert "'unsafe-eval'" not in response["Content-Security-Policy"]
