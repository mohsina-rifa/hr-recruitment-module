"""BR1.5, BR3.3, BR4.3: the weekend rule and the note and reason text rules, with no
database and no network. Every time is a fixed Dhaka date whose weekday is known:
Thursday 18, Friday 19, Saturday 20 and Sunday 21 June 2026."""

from datetime import UTC, datetime

import pytest

from interviews import rules
from interviews.serializers import CancelSerializer, CompleteSerializer
from interviews.tests.support import dhaka

BANGLA_NOTE = "প্রার্থী ভালো উত্তর দিয়েছেন।"


@pytest.mark.parametrize(
    ("start", "end", "field"),
    [
        # AC5.3.1: a Thursday start that runs into Friday names the end.
        (dhaka(2026, 6, 18, 23, 30), dhaka(2026, 6, 19, 0, 30), "ends_at"),
        # AC5.3.2
        (dhaka(2026, 6, 21, 10), dhaka(2026, 6, 21, 11), None),
        # AC5.3.3: Saturday 23:00 Dhaka is 17:00 UTC, still Saturday in Dhaka.
        (dhaka(2026, 6, 20, 23), dhaka(2026, 6, 20, 23, 59), "starts_at"),
        # AC5.3.4
        (dhaka(2026, 6, 18, 22), dhaka(2026, 6, 18, 23, 59), None),
        # AC5.3.5
        (dhaka(2026, 6, 19, 10), dhaka(2026, 6, 19, 11), "starts_at"),
        # AC5.3.6: the end is excluded, so ending at 00:00 Friday never touches Friday.
        (dhaka(2026, 6, 18, 23), dhaka(2026, 6, 19, 0), None),
        # AC5.3.7: a Saturday start names the start even when it ends on Sunday.
        (dhaka(2026, 6, 20, 23, 30), dhaka(2026, 6, 21, 0, 30), "starts_at"),
    ],
    ids=["ac5_3_1", "ac5_3_2", "ac5_3_3", "ac5_3_4", "ac5_3_5", "ac5_3_6", "ac5_3_7"],
)
def test_weekend_field_names_the_field_for_every_ac5_3_case(start, end, field):
    assert rules.weekend_field(start, end) == field


def test_thursday_23_00_to_friday_00_00_is_accepted_and_one_minute_more_names_ends_at():
    thursday_late = dhaka(2026, 6, 18, 23)

    assert rules.weekend_field(thursday_late, dhaka(2026, 6, 19, 0)) is None
    assert rules.weekend_field(thursday_late, dhaka(2026, 6, 19, 0, 1)) == "ends_at"


def test_friday_00_00_dhaka_is_thursday_18_00_utc_and_is_refused_by_its_start():
    friday_midnight = dhaka(2026, 6, 19, 0)

    assert friday_midnight.astimezone(UTC) == datetime(2026, 6, 18, 18, tzinfo=UTC)
    assert rules.weekend_field(friday_midnight, dhaka(2026, 6, 19, 1)) == "starts_at"


def test_sunday_00_00_dhaka_is_saturday_18_00_utc_and_is_accepted():
    sunday_midnight = dhaka(2026, 6, 21, 0)

    assert sunday_midnight.astimezone(UTC) == datetime(2026, 6, 20, 18, tzinfo=UTC)
    assert rules.weekend_field(sunday_midnight, dhaka(2026, 6, 21, 1)) is None


def test_clean_text_keeps_bangla_and_trims_the_spaces_around_it():
    assert rules.clean_text(f"  {BANGLA_NOTE}\n") == BANGLA_NOTE


def test_clean_text_turns_a_decomposed_letter_into_one_character():
    # "e" then U+0301 (combining acute) becomes U+00E9; the two look alike on screen.
    decomposed = "é"

    assert rules.clean_text(decomposed) == "é"
    assert len(rules.clean_text(decomposed)) == 1


def test_clean_text_of_none_is_empty():
    assert rules.clean_text(None) == ""


@pytest.mark.parametrize(("length", "valid"), [(500, True), (501, False)])
def test_a_reason_of_500_characters_is_kept_and_501_is_refused(length, valid):
    serializer = CancelSerializer(data={"reason": "ক" * length})

    assert serializer.is_valid() is valid
    if not valid:
        assert serializer.errors["reason"] == [rules.REASON_TOO_LONG_MESSAGE]


def test_a_reason_is_counted_after_trimming():
    serializer = CancelSerializer(data={"reason": f"  {'a' * 500}  "})

    assert serializer.is_valid()
    assert serializer.validated_data == {"reason": "a" * 500}


@pytest.mark.parametrize("reason", [None, "", "   "])
def test_a_missing_null_or_blank_reason_means_none(reason):
    serializer = CancelSerializer(data={} if reason is None else {"reason": reason})

    assert serializer.is_valid()
    assert serializer.validated_data == {"reason": ""}


@pytest.mark.parametrize(("length", "valid"), [(1000, True), (1001, False)])
def test_a_note_of_1000_characters_is_kept_and_1001_is_refused(length, valid):
    serializer = CompleteSerializer(data={"note": "ক" * length})

    assert serializer.is_valid() is valid
    if not valid:
        assert serializer.errors["note"] == [rules.NOTE_TOO_LONG_MESSAGE]


@pytest.mark.parametrize("data", [{}, {"note": None}, {"note": ""}, {"note": " \n "}])
def test_a_missing_null_empty_or_spaces_only_note_is_refused(data):
    serializer = CompleteSerializer(data=data)

    assert not serializer.is_valid()
    assert serializer.errors["note"] == [rules.NOTE_REQUIRED_MESSAGE]


def test_a_bangla_note_is_kept_trimmed():
    serializer = CompleteSerializer(data={"note": f" {BANGLA_NOTE} "})

    assert serializer.is_valid()
    assert serializer.validated_data["note"] == BANGLA_NOTE
