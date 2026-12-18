"""Move rules (BR1.1-BR1.3, BR1.6, BR1.7) and the page fallback, tested with plain values.
No database, no network."""

import unicodedata

import pytest

from applications.rules import (
    ACTIVE_STEPS,
    REASON_MAX,
    STEPS,
    Move,
    allowed_moves,
    allowed_moves_list,
    clean_reason,
)
from core.errors import Invalid
from core.pagination import paginate_or_first

FORWARD = Move("forward", False)
BACK = Move("back", True)
REJECT = Move("reject", False)
WITHDRAW = Move("withdraw", True)
UNDO = Move("undo_reject", True)


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        ("applied", {"screening": FORWARD, "rejected": REJECT, "withdrawn": WITHDRAW}),
        (
            "screening",
            {"interview": FORWARD, "applied": BACK, "rejected": REJECT, "withdrawn": WITHDRAW},
        ),
        (
            "interview",
            {"offer": FORWARD, "screening": BACK, "rejected": REJECT, "withdrawn": WITHDRAW},
        ),
        ("offer", {"hired": FORWARD, "interview": BACK, "rejected": REJECT, "withdrawn": WITHDRAW}),
        ("hired", {}),
        ("withdrawn", {}),
    ],
)
def test_br1_1_the_moves_from_each_step_follow_the_table_in_order(step, expected):
    moves = allowed_moves(step, "")

    assert moves == expected
    assert list(moves) == list(expected)


@pytest.mark.parametrize("rejected_from", ACTIVE_STEPS)
def test_br1_6_a_rejection_can_only_be_undone_to_the_step_it_came_from(rejected_from):
    assert allowed_moves("rejected", rejected_from) == {rejected_from: UNDO}


@pytest.mark.parametrize("rejected_from", ["", "hired", "rejected", "withdrawn"])
def test_br1_6_a_rejection_with_no_active_earlier_step_offers_no_move(rejected_from):
    assert allowed_moves("rejected", rejected_from) == {}


def test_ac4_4_2_table_an_applicant_at_offer_can_be_rejected_so_offer_is_remembered():
    # The API test follows in u5-interviews, where Offer becomes reachable.
    assert allowed_moves("offer", "")["rejected"] == REJECT


@pytest.mark.parametrize("step", STEPS)
def test_br1_1_no_step_ever_allows_moving_to_itself(step):
    for rejected_from in ("", *ACTIVE_STEPS):
        assert step not in allowed_moves(step, rejected_from)


@pytest.mark.parametrize(
    ("move", "needs_reason"),
    [(FORWARD, False), (BACK, True), (REJECT, False), (WITHDRAW, True), (UNDO, True)],
)
def test_br1_2_a_reason_is_required_to_go_back_withdraw_or_undo_only(move, needs_reason):
    assert move.reason_required is needs_reason


def test_br1_7_hired_and_withdrawn_are_final_in_the_api_shape_too():
    assert allowed_moves_list("hired", "") == allowed_moves_list("withdrawn", "") == []


def test_br4_5_the_api_shape_lists_target_kind_and_reason_required():
    assert allowed_moves_list("rejected", "interview") == [
        {"to_step": "interview", "kind": "undo_reject", "reason_required": True}
    ]


def test_br1_3_a_bangla_reason_is_kept_unchanged_and_only_trimmed():
    assert clean_reason("  প্রার্থী অন্য চাকরি নিয়েছেন।\n") == "প্রার্থী অন্য চাকরি নিয়েছেন।"


def test_br1_3_a_decomposed_reason_is_stored_composed():
    assert clean_reason(unicodedata.normalize("NFD", "Café")) == "Café"


@pytest.mark.parametrize(("length", "fits"), [(REASON_MAX, True), (REASON_MAX + 1, False)])
def test_br1_3_a_reason_is_measured_in_characters_after_cleaning(length, fits):
    reason = clean_reason(" " + "ক" * length + " ")

    assert (len(reason) <= REASON_MAX) is fits


@pytest.mark.parametrize("value", [None, "", "   "])
def test_br1_2_no_reason_cleans_to_empty(value):
    assert clean_reason(value) == ""


class FakeQuerySet(list):
    """Just what paginate needs: count() and slicing."""

    def count(self):
        return len(self)


def test_paginate_or_first_returns_the_asked_page_when_it_has_rows():
    page = paginate_or_first(FakeQuerySet(range(5)), {"page": "2", "page_size": "2"})

    assert (page["page"], page["results"], page["count"]) == (2, [2, 3], 5)


def test_paginate_or_first_falls_back_to_page_1_past_the_end_keeping_the_page_size():
    page = paginate_or_first(FakeQuerySet(range(5)), {"page": "9", "page_size": "2"})

    assert (page["page"], page["page_size"], page["results"]) == (1, 2, [0, 1])


def test_paginate_or_first_keeps_an_empty_page_1_for_an_empty_list():
    page = paginate_or_first(FakeQuerySet(), {"page": "1"})

    assert (page["page"], page["results"]) == (1, [])


@pytest.mark.parametrize(
    ("params", "field"), [({"page": "x"}, "page"), ({"page_size": "101"}, "page_size")]
)
def test_paginate_or_first_never_hides_an_invalid_page_or_page_size(params, field):
    with pytest.raises(Invalid) as refused:
        paginate_or_first(FakeQuerySet(range(5)), params)

    assert field in refused.value.fields
