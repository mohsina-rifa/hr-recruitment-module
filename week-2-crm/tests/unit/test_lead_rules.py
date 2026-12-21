"""Lead rules on plain values: no database and no network (BR2.3 to BR2.5, BR2.9, BR2.14)."""

import pytest

from accounts.models import AppUser, Role
from crm.api_errors import ValidationFailed
from crm.paging import PAGE_SIZE, parse_page
from leads import rules
from leads.models import Lead


def test_a_lead_keeps_exactly_one_owner():
    owner_fields = [f for f in Lead._meta.get_fields() if f.related_model is AppUser]
    assert [f.name for f in owner_fields if f.concrete] == ["owner"]
    assert owner_fields[0].many_to_one


def test_rejects_an_assignee_that_is_a_manager():
    assert rules.owner_role_error(Role.MANAGER) is not None


def test_accepts_an_assignee_that_is_a_salesperson():
    assert rules.owner_role_error(Role.SALESPERSON) is None


def test_rejects_an_assignee_that_does_not_exist():
    assert rules.owner_role_error(None) is not None


def test_rejects_reassignment_to_the_current_owner():
    assert rules.same_owner_error(7, 7) is not None


def test_accepts_reassignment_to_another_salesperson():
    assert rules.same_owner_error(7, 8) is None


@pytest.mark.parametrize("value", [None, "7", 7.5, True, [3]])
def test_rejects_an_assignee_that_is_missing_or_not_a_whole_number(value):
    assert rules.assignee_error(value) is not None


def test_accepts_a_whole_number_assignee():
    assert rules.assignee_error(7) is None


@pytest.mark.parametrize("value", [None, "", "   ", "x" * 201, 42])
def test_rejects_a_blank_or_too_long_name(value):
    assert rules.name_error(value) is not None


@pytest.mark.parametrize("value", ["Acme", "x" * 200, "নমুনা ফ্যাশন হাউস"])
def test_accepts_a_name_up_to_200_characters_in_bangla_or_english(value):
    assert rules.name_error(value) is None


def test_page_defaults_to_the_first_page():
    assert parse_page(None) == 1
    assert PAGE_SIZE == 50


@pytest.mark.parametrize("raw", ["0", "-1", "abc", "1.5", ""])
def test_a_bad_page_value_is_refused_naming_page(raw):
    with pytest.raises(ValidationFailed) as caught:
        parse_page(raw)
    assert "page" in caught.value.fields


def test_a_good_page_value_is_accepted():
    assert parse_page("3") == 3


def test_search_error_accepts_no_search_and_exactly_200_characters():
    from leads.rules import search_error

    assert search_error(None) is None
    assert search_error("x" * 200) is None


def test_search_error_refuses_201_characters_with_the_limit():
    from leads.rules import search_error

    assert search_error("x" * 201) == "Must be at most 200 characters."
