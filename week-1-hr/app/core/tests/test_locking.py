"""NFR7.2: write transactions wait at most 5 s for a lock; lock failures become TryAgain."""

import pytest
from django.db import OperationalError, connection

from core.errors import TryAgain
from core.locking import locked
from core.tests.support import db_error


@pytest.mark.django_db
def test_locked_sets_a_5_second_lock_timeout_inside_the_transaction():
    with locked(), connection.cursor() as cursor:
        cursor.execute("SHOW lock_timeout")
        assert cursor.fetchone()[0] == "5s"


@pytest.mark.django_db
@pytest.mark.parametrize("sqlstate", ["40P01", "55P03"])
def test_locked_turns_a_deadlock_or_lock_timeout_into_try_again(sqlstate):
    with pytest.raises(TryAgain), locked():
        raise db_error(OperationalError, sqlstate)


@pytest.mark.django_db
def test_locked_lets_other_database_errors_through():
    with pytest.raises(OperationalError), locked():
        raise db_error(OperationalError, "08006")
