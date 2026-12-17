import unicodedata

from accounts.models import normalise_staff_email


def test_an_email_typed_with_decomposed_characters_matches_its_composed_form():
    composed = "r\u00e9za@acme.test"
    decomposed = unicodedata.normalize("NFD", composed)

    assert decomposed != composed
    assert normalise_staff_email(decomposed) == normalise_staff_email(composed)


def test_an_email_is_trimmed_and_lower_cased():
    assert normalise_staff_email("  Recruiter@Acme.TEST ") == "recruiter@acme.test"
