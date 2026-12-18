"""Write transactions with a bounded wait for row locks.

Lock order, always: job -> application -> interview advisory keys (sorted) ->
interview/offer rows. Taking locks in one
order means two workflows cannot wait on each other; the 5 s timeout is the
safety net, and a deadlock or timeout answers 409 try_again. Nothing retries
automatically, so a request never runs twice.
"""

from contextlib import contextmanager

from django.db import DatabaseError, connection, transaction

from core.errors import TryAgain, is_lock_failure


@contextmanager
def locked():
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET LOCAL lock_timeout = '5s'")
            yield
    except DatabaseError as exc:
        if is_lock_failure(exc):
            raise TryAgain() from exc
        raise
