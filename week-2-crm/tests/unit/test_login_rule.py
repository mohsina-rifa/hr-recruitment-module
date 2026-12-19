"""Unit tests for the login rule, password hashing and the permission order.

No database and no network: AppUser objects are built in memory.
"""

import pytest

from accounts.models import AppUser, Role
from accounts.permissions import require_owner, require_role, require_signed_in
from accounts.services import credentials_match
from crm.api_errors import Forbidden, NotFound, Unauthorized

PASSWORD = "correct-horse-1"


def make_user(role=Role.SALESPERSON, pk=1, password=PASSWORD):
    user = AppUser(pk=pk, email=f"user{pk}@example.test", role=role, full_name="Test User")
    user.set_password(password)
    return user


def test_correct_email_and_password_start_a_session():
    assert credentials_match(make_user(), PASSWORD) is True


def test_wrong_password_is_refused():
    assert credentials_match(make_user(), "wrong-password") is False


def test_unknown_email_is_refused():
    assert credentials_match(None, PASSWORD) is False


def test_password_stored_as_hash():
    user = make_user()
    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("pbkdf2_sha256$")


def test_same_password_gets_different_salted_hashes():
    assert make_user(pk=1).password_hash != make_user(pk=2).password_hash


def test_no_session_is_refused_with_401():
    with pytest.raises(Unauthorized) as info:
        require_signed_in(None)
    assert info.value.status_code == 401


def test_no_session_on_a_role_check_is_401_not_403():
    with pytest.raises(Unauthorized):
        require_role(None, Role.MANAGER)


def test_wrong_role_is_refused_with_403():
    with pytest.raises(Forbidden) as info:
        require_role(make_user(Role.SALESPERSON), Role.MANAGER)
    assert info.value.status_code == 403


def test_another_salesperson_record_returns_404():
    record = type("Record", (), {"owner_id": 99})()
    with pytest.raises(NotFound) as info:
        require_owner(make_user(Role.SALESPERSON, pk=1), record)
    assert info.value.status_code == 404


def test_ownership_checked_on_server_not_screen():
    # The check reads only the server-side user and record; no request field can change it.
    record = type("Record", (), {"owner_id": 2})()
    with pytest.raises(NotFound):
        require_owner(make_user(Role.SALESPERSON, pk=1), record)
    assert require_owner(make_user(Role.SALESPERSON, pk=2), record).pk == 2


def test_manager_returns_any_record():
    record = type("Record", (), {"owner_id": 99})()
    manager = make_user(Role.MANAGER, pk=5)
    assert require_owner(manager, record) is manager


def test_check_order_is_401_then_403_then_404():
    record = type("Record", (), {"owner_id": 99})()
    salesperson = make_user(Role.SALESPERSON, pk=1)
    # A salesperson who is not the owner fails the role check first when the route needs a manager.
    with pytest.raises(Forbidden):
        require_role(salesperson, Role.MANAGER)
    with pytest.raises(NotFound):
        require_owner(salesperson, record)
    with pytest.raises(Unauthorized):
        require_owner(None, record)
