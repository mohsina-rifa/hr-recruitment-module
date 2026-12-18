"""Offer rules (BR1.3, BR1.4, BR2.1, BR3.1-BR3.3, BR4.1, BR5.1, BR5.2, BR8.2) tested with plain
values. No database and no network: offers, clauses, applications and jobs are SimpleNamespaces.
"""

from datetime import UTC, date, datetime
from itertools import product
from types import SimpleNamespace

import pytest

from core.errors import Conflict, Invalid
from offers import rules

TODAY = date(2026, 6, 14)
YESTERDAY = date(2026, 6, 13)
MORNING = datetime(2026, 6, 14, 4, 0, tzinfo=UTC)  # 10:00 Dhaka
LAST_SECOND = datetime(2026, 6, 14, 17, 59, 59, tzinfo=UTC)  # 23:59:59 Dhaka on 14 June
CUTOFF = datetime(2026, 6, 14, 18, 0, tzinfo=UTC)  # 00:00:00 Dhaka on 15 June
STATUSES = ("draft", "sent", "accepted", "declined", "expired", "withdrawn")
ALLOWED = {
    ("draft", "sent"),
    ("draft", "withdrawn"),
    ("sent", "accepted"),
    ("sent", "declined"),
    ("sent", "expired"),
    ("sent", "withdrawn"),
    ("accepted", "withdrawn"),
}


def offer(status="sent", expires_on=TODAY):
    return SimpleNamespace(status=status, expires_on=expires_on)


def clause(clause_id, group, position):
    return SimpleNamespace(id=clause_id, group=group, position=position)


def job(salary_min=40000, salary_max=60000, employment_type="permanent"):
    return SimpleNamespace(
        salary_min=salary_min, salary_max=salary_max, employment_type=employment_type
    )


def application(salary_min=40000, salary_max=60000, employment_type="permanent"):
    return SimpleNamespace(
        snapshot_salary_min=salary_min,
        snapshot_salary_max=salary_max,
        snapshot_employment_type=employment_type,
    )


# BR5.1: a Sent offer expires at 00:00:00 Dhaka on the day after its expiry date.


def test_br5_1_a_sent_offer_is_not_expired_at_23_59_59_dhaka_on_its_expiry_date():
    assert rules.offer_is_expired(offer(), LAST_SECOND) is False
    assert rules.status_on_read(offer(), LAST_SECOND) == "sent"


def test_br5_1_a_sent_offer_is_expired_at_00_00_00_dhaka_on_the_next_day():
    assert rules.offer_is_expired(offer(), CUTOFF) is True
    assert rules.status_on_read(offer(), CUTOFF) == "expired"


@pytest.mark.parametrize("status", ["draft", "accepted", "declined", "withdrawn"])
def test_br5_1_only_a_sent_offer_expires(status):
    assert rules.offer_is_expired(offer(status), CUTOFF) is False
    assert rules.status_on_read(offer(status), CUTOFF) == status


# BR1.4: the common clauses, then the type's clauses, each group in catalogue order.

CATALOGUE = [
    clause(1, "permanent", 20),
    clause(2, "common", 20),
    clause(3, "contract", 10),
    clause(4, "common", 10),
    clause(5, "permanent", 10),
    clause(6, "contract", 20),
]


def test_br1_4_a_permanent_letter_has_the_common_then_the_permanent_clauses_in_order():
    assert [c.id for c in rules.clauses_for(CATALOGUE, "permanent")] == [4, 2, 5, 1]


def test_br1_4_a_contract_letter_has_the_common_then_the_contract_clauses_in_order():
    assert [c.id for c in rules.clauses_for(CATALOGUE, "contract")] == [4, 2, 3, 6]


def test_br1_4_clauses_at_the_same_position_keep_their_id_order():
    tied = [clause(9, "common", 10), clause(8, "common", 10)]

    assert [c.id for c in rules.clauses_for(tied, "contract")] == [8, 9]


# BR2.1: the job's current terms against the application's snapshot.


def test_br2_1_no_difference_means_no_warning():
    assert rules.snapshot_warnings(application(), job()) == []


def test_br2_1_a_changed_salary_range_names_both_ranges():
    warnings = rules.snapshot_warnings(application(), job(salary_max=70000))

    assert warnings == [{"field": "salary", "applied": "40,000–60,000", "now": "40,000–70,000"}]


def test_br2_1_a_changed_type_names_both_types():
    warnings = rules.snapshot_warnings(application(), job(employment_type="contract"))

    assert warnings == [{"field": "employment_type", "applied": "permanent", "now": "contract"}]


def test_br2_1_both_differences_are_named_salary_first():
    warnings = rules.snapshot_warnings(
        application(), job(salary_min=45000, employment_type="contract")
    )

    assert [warning["field"] for warning in warnings] == ["salary", "employment_type"]


# BR1.3: the recruiter's salary lies inside the job's current range, both ends included.


@pytest.mark.parametrize(("salary", "inside"), [(39999, False), (40000, True), (60000, True)])
def test_br1_3_salary_in_range_includes_both_ends(salary, inside):
    assert rules.salary_in_range(salary, job()) is inside


def test_br1_3_a_salary_above_the_range_is_refused_naming_salary_and_the_range():
    with pytest.raises(Invalid) as raised:
        rules.check_salary(60001, job())

    assert raised.value.fields == {
        "salary": ["Enter a salary between 40,000 and 60,000 BDT, the job's current range."]
    }


# BR5.2: which offers hold an opening.


def test_br5_2_a_sent_offer_holds_an_opening_until_its_cutoff():
    assert rules.reserves_opening("sent", "offer", TODAY, LAST_SECOND) is True
    assert rules.reserves_opening("sent", "offer", TODAY, CUTOFF) is False


def test_br5_2_an_accepted_offer_holds_an_opening_until_the_applicant_is_hired():
    assert rules.reserves_opening("accepted", "offer", TODAY, CUTOFF) is True


def test_br5_2_a_hired_applicants_accepted_offer_is_not_counted_again():
    assert rules.reserves_opening("accepted", "hired", TODAY, MORNING) is False


@pytest.mark.parametrize("status", ["draft", "declined", "expired", "withdrawn"])
def test_br5_2_draft_and_final_offers_hold_no_opening(status):
    assert rules.reserves_opening(status, "offer", TODAY, MORNING) is False


@pytest.mark.parametrize(
    ("openings", "hired", "reserved", "refused"),
    [(2, 1, 0, False), (2, 1, 1, True), (2, 2, 0, True), (3, 1, 1, False)],
)
def test_br3_3_sending_needs_one_opening_left_after_hired_and_reserved(
    openings, hired, reserved, refused
):
    if refused:
        with pytest.raises(Conflict, match="No opening left on this job."):
            rules.check_opening(openings, hired, reserved)
    else:
        rules.check_opening(openings, hired, reserved)


# The offer state machine: every permitted and every forbidden transition.


@pytest.mark.parametrize(("status", "to_status"), list(product(STATUSES, STATUSES)))
def test_every_permitted_and_forbidden_offer_transition(status, to_status):
    assert rules.can_change(status, to_status) is ((status, to_status) in ALLOWED)


# BR3.1, BR3.2: a Draft's expiry date changes; a Draft is sent with today or a later date.


@pytest.mark.parametrize("status", ["sent", "accepted", "declined", "expired", "withdrawn"])
def test_br3_1_only_a_drafts_expiry_date_can_change(status):
    rules.check_expiry_change("draft")
    with pytest.raises(Conflict):
        rules.check_expiry_change(status)


def test_br3_2_a_draft_expiring_today_in_dhaka_can_be_sent():
    rules.check_send("draft", TODAY, LAST_SECOND)


@pytest.mark.parametrize(("expires_on", "now"), [(None, MORNING), (YESTERDAY, MORNING)])
def test_br3_2_a_missing_or_past_expiry_date_is_refused_naming_expires_on(expires_on, now):
    with pytest.raises(Invalid) as raised:
        rules.check_send("draft", expires_on, now)

    assert list(raised.value.fields) == ["expires_on"]


def test_br3_2_an_expiry_date_of_today_is_past_from_00_00_dhaka_the_next_day():
    with pytest.raises(Invalid):
        rules.check_send("draft", TODAY, CUTOFF)


def test_br3_2_only_a_draft_can_be_sent():
    with pytest.raises(Conflict, match="Only a Draft offer can be sent."):
        rules.check_send("sent", TODAY, MORNING)


# BR4.1, BR8.2: responses and withdrawals.


@pytest.mark.parametrize("response", ["accepted", "declined"])
def test_br4_1_a_sent_offer_takes_either_response(response):
    rules.check_response("sent", response)


def test_br4_1_an_expired_offer_says_it_has_expired():
    with pytest.raises(Conflict, match="This offer has expired"):
        rules.check_response("expired", "accepted")


@pytest.mark.parametrize("status", ["draft", "accepted", "declined", "withdrawn"])
def test_br4_1_an_offer_that_is_not_sent_takes_no_response(status):
    with pytest.raises(Conflict, match="only for a Sent offer"):
        rules.check_response(status, "accepted")


@pytest.mark.parametrize("status", ["draft", "sent", "accepted"])
def test_br8_2_a_draft_sent_or_accepted_offer_can_be_withdrawn(status):
    rules.check_withdraw(status)


def test_br8_2_an_expired_offer_cannot_be_withdrawn_and_says_why():
    with pytest.raises(Conflict, match="has expired"):
        rules.check_withdraw("expired")


@pytest.mark.parametrize("status", ["declined", "withdrawn"])
def test_br8_2_a_final_offer_cannot_be_withdrawn(status):
    with pytest.raises(Conflict, match="Only a Draft, Sent or Accepted"):
        rules.check_withdraw(status)
