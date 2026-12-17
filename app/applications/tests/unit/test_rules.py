"""BR2.1, BR2.2, BR3.1: the pure apply rules, run without the database."""

import unicodedata

import pytest

from applications import rules

BANGLA = "নুসরাত জাহান"


@pytest.mark.parametrize(
    "typed",
    ["nusrat@example.com", "Nusrat@Example.com", "  NUSRAT@EXAMPLE.COM ", "\tnusrat@example.com\n"],
)
def test_br3_1_normalise_email_ignores_case_and_surrounding_spaces(typed):
    assert rules.normalise_email(typed) == "nusrat@example.com"


def test_br3_1_normalise_email_matches_composed_and_decomposed_characters():
    composed = "rené@example.com"
    decomposed = unicodedata.normalize("NFD", composed)
    assert decomposed != composed

    assert rules.normalise_email(decomposed) == rules.normalise_email(composed)


def test_br3_1_normalise_email_is_the_same_rule_as_staff_emails():
    from accounts.models import normalise_staff_email

    typed = "  Tanvir@ACME.example "
    assert rules.normalise_email(typed) == normalise_staff_email(typed)


@pytest.mark.parametrize(
    "email", ["nusrat@example.com", "a@b", "  nusrat@example.com  ", "নুসরাত@example.com"]
)
def test_br2_2_valid_email_accepts_one_at_with_text_on_both_sides(email):
    assert rules.valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    ["", "   ", "nusrat.example.com", "@example.com", "nusrat@", "nu@srat@example.com", "@"],
)
def test_br2_2_valid_email_refuses_a_missing_or_doubled_at_or_an_empty_side(email):
    assert rules.valid_email(email) is False


def test_br2_2_valid_email_accepts_254_characters_and_refuses_255():
    domain = "@example.com"
    assert rules.valid_email("a" * (254 - len(domain)) + domain) is True
    assert rules.valid_email("a" * (255 - len(domain)) + domain) is False


def test_br2_2_valid_email_counts_length_after_trimming():
    email = "a" * 242 + "@example.com"
    assert rules.valid_email(f"   {email}   ") is True


def test_br2_1_clean_full_name_keeps_a_bangla_name_unchanged():
    assert rules.clean_full_name(BANGLA) == BANGLA


def test_br2_1_clean_full_name_nfc_normalises_and_trims():
    decomposed = unicodedata.normalize("NFD", "Ángel Rahman")
    assert rules.clean_full_name(f"  {decomposed} ") == "Ángel Rahman"


def test_br2_1_clean_full_name_accepts_150_bangla_characters_and_refuses_151():
    assert rules.clean_full_name("ক" * 150) == "ক" * 150
    assert rules.clean_full_name("ক" * 151) is None


@pytest.mark.parametrize("name", ["", "   ", "\n\t"])
def test_br2_1_clean_full_name_refuses_an_empty_name(name):
    assert rules.clean_full_name(name) is None


def test_br2_1_clean_full_name_counts_length_after_trimming():
    assert rules.clean_full_name("  " + "a" * 150 + "  ") == "a" * 150
