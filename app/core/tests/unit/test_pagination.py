"""BR4.5 paging rules. No database: a list stands in for the query."""

import pytest

from core.errors import Invalid
from core.pagination import PageRequest, page_request, paginate


class FakeQuery(list):
    def count(self):
        return len(self)


def test_page_and_page_size_default_to_1_and_20():
    assert page_request({}) == PageRequest(page=1, page_size=20)


def test_empty_values_fall_back_to_the_defaults():
    assert page_request({"page": "", "page_size": ""}) == PageRequest(page=1, page_size=20)


def test_page_size_of_100_is_allowed():
    assert page_request({"page_size": "100"}).page_size == 100


@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({"page_size": "101"}, "page_size"),
        ({"page_size": "0"}, "page_size"),
        ({"page_size": "ten"}, "page_size"),
        ({"page": "0"}, "page"),
        ({"page": "-3"}, "page"),
        ({"page": "2.5"}, "page"),
    ],
)
def test_invalid_page_values_raise_invalid_naming_the_field(params, field):
    with pytest.raises(Invalid) as raised:
        page_request(params)

    assert list(raised.value.fields) == [field]


def test_paginate_answers_count_page_page_size_and_the_slice():
    rows = FakeQuery(range(45))

    page = paginate(rows, {"page": "3", "page_size": "20"})

    assert page == {"count": 45, "page": 3, "page_size": 20, "results": list(range(40, 45))}


def test_a_page_past_the_end_is_empty():
    assert paginate(FakeQuery(range(5)), {"page": "9"})["results"] == []
