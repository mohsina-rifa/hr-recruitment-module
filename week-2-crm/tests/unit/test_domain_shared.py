"""Unit tests for domain_shared: no database and no network."""

from datetime import UTC, datetime, timedelta

import pytest

from domain_shared.locks import lock_lead, lock_planned
from domain_shared.time_core import dhaka_now, normalize_minute


def test_dhaka_time_is_utc_plus_six():
    assert dhaka_now().utcoffset() == timedelta(hours=6)


def test_dhaka_now_is_the_current_instant():
    before = datetime.now(UTC)
    now = dhaka_now()
    after = datetime.now(UTC)
    assert before <= now <= after


def test_seconds_are_removed_for_comparison():
    # 04:30:45 UTC is 10:30:45 Dhaka; the minute comparison uses 10:30.
    result = normalize_minute(datetime(2026, 12, 19, 4, 30, 45, 123456, tzinfo=UTC))
    assert (result.hour, result.minute, result.second, result.microsecond) == (10, 30, 0, 0)


def test_minute_normalization_uses_dhaka_time():
    # 23:59 UTC on 18 Dec is 05:59 on 19 Dec in Dhaka.
    result = normalize_minute(datetime(2026, 12, 18, 23, 59, 30, tzinfo=UTC))
    assert result.date().isoformat() == "2026-12-19"
    assert (result.hour, result.minute) == (5, 59)


def test_dhaka_day_starts_at_midnight_dhaka():
    # 18:00 UTC on 18 Dec is exactly 00:00 on 19 Dec in Dhaka.
    result = normalize_minute(datetime(2026, 12, 18, 18, 0, 0, tzinfo=UTC))
    assert result.date().isoformat() == "2026-12-19"
    assert (result.hour, result.minute) == (0, 0)


def test_naive_time_is_refused():
    with pytest.raises(ValueError):
        normalize_minute(datetime(2026, 12, 19, 10, 0))


def test_lock_lead_refuses_to_run_outside_a_transaction():
    with pytest.raises(RuntimeError):
        lock_lead(1)


def test_lock_planned_refuses_to_run_outside_a_transaction():
    # The U1 stub raised NotImplementedError; U3 builds the lock, which still refuses to run
    # without a transaction (it needs the transaction to hold the row locks).
    with pytest.raises(RuntimeError):
        lock_planned([1])
