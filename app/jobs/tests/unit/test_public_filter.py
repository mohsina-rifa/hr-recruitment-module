"""Public search query validation (BR2.2, BR2.3, BR3.2, BR3.4, BR3.6). No database.

The filter itself (BR3.1, BR3.3, BR3.5) needs the database and is tested in
test_us2_2_search.py.
"""

import unicodedata

import pytest
from rest_framework.exceptions import ValidationError

from jobs.filters import NEWEST_FIRST, nfc, parse_public_query


def _fields(params):
    with pytest.raises(ValidationError) as raised:
        parse_public_query(params)
    return {name: [str(text) for text in texts] for name, texts in raised.value.detail.items()}


def test_an_empty_query_gives_the_defaults():
    query = parse_public_query({})

    assert query.search == {}
    assert (query.page.page, query.page.page_size) == (1, 20)


def test_empty_form_fields_count_as_not_given():
    query = parse_public_query({"q": " ", "salary_min": "", "department": ""})

    assert query.search == {}


def test_a_full_valid_query_is_typed_and_kept():
    query = parse_public_query(
        {
            "q": " Developer ",
            "department": "Engineering",
            "location": "Dhaka",
            "employment_type": "contract",
            "salary_min": "1000",
            "salary_max": "2000",
            "ordering": NEWEST_FIRST,
            "page": "3",
            "page_size": "100",
        }
    )

    assert query.search == {
        "q": "Developer",
        "department": "Engineering",
        "location": "Dhaka",
        "employment_type": "contract",
        "salary_min": 1000,
        "salary_max": 2000,
        "ordering": NEWEST_FIRST,
    }
    assert (query.page.page, query.page.page_size) == (3, 100)


def test_a_keyword_of_101_characters_is_refused_with_a_message():
    assert _fields({"q": "a" * 101}) == {"q": ["Enter at most 100 characters."]}


def test_the_keyword_length_is_counted_in_characters_not_bytes():
    assert parse_public_query({"q": "ক" * 100}).search["q"] == "ক" * 100


def test_the_keyword_department_and_location_are_nfc_normalised():
    decomposed = unicodedata.normalize("NFD", "কো")
    search = parse_public_query(
        {"q": decomposed, "department": decomposed, "location": decomposed}
    ).search

    assert search == {"q": nfc(decomposed), "department": nfc("কো"), "location": nfc("কো")}
    assert search["q"] != decomposed


def test_an_unknown_employment_type_is_refused():
    assert _fields({"employment_type": "internship"}) == {
        "employment_type": ["Choose permanent or contract."]
    }


@pytest.mark.parametrize(
    ("value", "message"),
    [("-1", "Enter a whole number of 0 or more."), ("1.5", "Enter a whole number.")],
)
def test_a_salary_end_must_be_a_whole_number_of_0_or_more(value, message):
    assert _fields({"salary_max": value}) == {"salary_max": [message]}


def test_a_minimum_salary_above_the_maximum_is_refused_naming_salary_min():
    assert _fields({"salary_min": "5", "salary_max": "4"}) == {
        "salary_min": ["The minimum salary cannot be above the maximum salary."]
    }


def test_equal_salary_ends_are_accepted():
    assert parse_public_query({"salary_min": "5", "salary_max": "5"}).search["salary_min"] == 5


def test_any_ordering_but_newest_first_is_refused():
    assert _fields({"ordering": "published_at"}) == {
        "ordering": ["Only newest first (-published_at) is offered."]
    }


@pytest.mark.parametrize(
    ("params", "field"),
    [({"page": "0"}, "page"), ({"page_size": "101"}, "page_size"), ({"page": "x"}, "page")],
)
def test_bad_page_values_are_refused_naming_the_field(params, field):
    assert list(_fields(params)) == [field]


def test_bad_page_and_page_size_are_both_named():
    assert set(_fields({"page": "0", "page_size": "0"})) == {"page", "page_size"}
