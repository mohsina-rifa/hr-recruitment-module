"""Event facts on plain values: no database, no network (BR5.9).

Covers AC5.3.2 (REASSIGNED, CREATED), AC5.3.3 (PLANNED, RESCHEDULED) and AC5.3.4 (DONE, CANCELLED).
"""

from datetime import UTC, datetime

from domain_shared.time_core import dhaka_label
from history.rules import facts_for

NAMES = {1: "Fake Manager", 2: "Fake Salesperson One", 3: "Fake Salesperson Two"}


def test_ac532_reassigned_shows_the_from_and_to_owner_names():
    facts = facts_for("REASSIGNED", {"from": 2, "to": 3}, NAMES)
    assert facts == {"from_owner": "Fake Salesperson One", "to_owner": "Fake Salesperson Two"}


def test_ac532_created_shows_the_owner_name():
    assert facts_for("CREATED", {"owner_id": 2}, NAMES) == {"owner": "Fake Salesperson One"}


def test_ac533_planned_shows_the_kind_and_the_time():
    detail = {"follow_up_id": 7, "kind": "CALL", "scheduled_at": "2026-12-16 10:00"}
    assert facts_for("PLANNED", detail, NAMES) == {"kind": "CALL", "time": "2026-12-16 10:00"}


def test_ac533_rescheduled_shows_the_from_and_to_time():
    detail = {"follow_up_id": 7, "from": "2026-12-16 10:00", "to": "2026-12-17 11:30"}
    assert facts_for("RESCHEDULED", detail, NAMES) == {
        "from_time": "2026-12-16 10:00",
        "to_time": "2026-12-17 11:30",
    }


def test_ac534_done_shows_the_outcome():
    assert facts_for("DONE", {"follow_up_id": 7, "outcome": "Agreed"}, NAMES) == {
        "outcome": "Agreed"
    }


def test_ac534_cancelled_shows_the_reason():
    assert facts_for("CANCELLED", {"follow_up_id": 7, "reason": "Client away"}, NAMES) == {
        "reason": "Client away"
    }


def test_an_unknown_owner_id_shows_an_empty_name_and_does_not_fail():
    assert facts_for("REASSIGNED", {"from": 99, "to": 2}, NAMES) == {
        "from_owner": "",
        "to_owner": "Fake Salesperson One",
    }


def test_an_unknown_event_type_shows_no_facts():
    assert facts_for("SOMETHING_ELSE", {"x": 1}, NAMES) == {}


def test_ac415_history_time_is_shown_in_dhaka_time_with_the_label():
    # 04:00 UTC is 10:00 in Dhaka (UTC+6); the label names the zone (AC4.3.5).
    moment = datetime(2026, 12, 16, 4, 0, tzinfo=UTC)
    assert dhaka_label(moment) == "2026-12-16 10:00 Dhaka time"
