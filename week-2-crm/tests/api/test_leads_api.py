"""Lead endpoints and lead pages: each endpoint once with good and once with bad input.

Tests are named after the acceptance criterion or edge case they cover (US2.1 to US2.4).
"""

import logging
import threading

import pytest
from django.db import connection
from django.test import override_settings
from rest_framework.test import APIClient

from history.models import LeadEvent
from leads.models import Lead
from tests.api.conftest import MANAGER_EMAIL, OTHER_SALES_EMAIL, SALES_EMAIL, sign_in

pytestmark = pytest.mark.django_db

BANGLA_NAME = "নমুনা ফ্যাশন হাউস"


@pytest.fixture
def manager_client(client, manager):
    sign_in(client, MANAGER_EMAIL)
    return client


@pytest.fixture
def sales_client(client, salesperson):
    sign_in(client, SALES_EMAIL)
    return client


def make_lead(owner, name="Acme Tees Buyer"):
    return Lead.objects.create(name=name, owner=owner)


# --- create (US2.1, US2.2) ---------------------------------------------------------------


def test_manager_creates_a_lead_with_one_salesperson_as_owner(manager_client, salesperson):
    response = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 201
    body = response.json()
    assert (body["name"], body["owner_id"]) == ("Acme", salesperson.pk)
    assert Lead.objects.get(pk=body["id"]).owner_id == salesperson.pk


def test_lead_without_an_owner_returns_422_naming_assignee(manager_client):
    response = manager_client.post("/api/leads", {"name": "Acme"}, format="json")
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert list(error["fields"]) == ["assignee"]
    assert Lead.objects.count() == 0


def test_creation_is_recorded_in_history_with_the_manager_and_the_time(
    manager_client, manager, salesperson
):
    lead_id = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    ).json()["id"]
    event = LeadEvent.objects.get(lead_id=lead_id)
    assert (event.event_type, event.actor_id) == ("CREATED", manager.pk)
    assert event.detail == {"owner_id": salesperson.pk}
    assert event.occurred_at is not None


def test_lead_shows_the_owner_name(manager_client, salesperson):
    response = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.json()["owner_name"] == "Fake Salesperson One"


@pytest.mark.parametrize("name", [None, "", "   ", "x" * 201])
def test_a_blank_or_201_character_name_returns_422_naming_name(manager_client, salesperson, name):
    response = manager_client.post(
        "/api/leads", {"name": name, "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["name"]


def test_a_name_of_200_characters_is_accepted(manager_client, salesperson):
    response = manager_client.post(
        "/api/leads", {"name": "x" * 200, "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 201


@pytest.mark.parametrize("assignee", ["abc", 99999, 10**30, True])
def test_an_unknown_or_non_integer_assignee_returns_422_naming_assignee(manager_client, assignee):
    response = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": assignee}, format="json"
    )
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["assignee"]


def test_a_manager_as_owner_returns_422_naming_assignee(manager_client, manager):
    response = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": manager.pk}, format="json"
    )
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["assignee"]


def test_a_body_that_is_not_an_object_names_both_fields(manager_client):
    response = manager_client.post("/api/leads", ["not", "an", "object"], format="json")
    assert response.status_code == 422
    assert set(response.json()["error"]["fields"]) == {"name", "assignee"}


def test_a_bangla_name_is_stored_and_returned_as_entered(manager_client, salesperson):
    created = manager_client.post(
        "/api/leads", {"name": BANGLA_NAME, "assignee": salesperson.pk}, format="json"
    ).json()
    assert created["name"] == BANGLA_NAME
    assert manager_client.get(f"/api/leads/{created['id']}").json()["name"] == BANGLA_NAME


def test_creating_a_lead_without_signing_in_returns_401(client, salesperson):
    response = client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_salesperson_creating_a_lead_returns_403(sales_client, salesperson):
    response = sales_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_refused_creation_leaves_the_lead_list_unchanged(sales_client, salesperson):
    make_lead(salesperson)
    sales_client.post("/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json")
    assert Lead.objects.count() == 1
    assert LeadEvent.objects.count() == 0


def test_the_403_body_names_the_refusal_and_has_no_stack_trace(sales_client, salesperson):
    response = sales_client.post("/api/leads", {"name": "Acme"}, format="json")
    text = response.content.decode()
    assert response.json()["error"]["message"] == "Your role is not allowed to do this."
    assert "Traceback" not in text
    assert 'File "' not in text


@pytest.mark.parametrize(
    "payload", [{"name": "Acme", "assignee": 1}, {"name": "", "assignee": "bad"}, {}]
)
def test_salesperson_gets_403_for_good_and_for_bad_create_input(sales_client, payload):
    assert sales_client.post("/api/leads", payload, format="json").status_code == 403


def test_a_signed_in_post_without_the_csrf_token_is_refused(csrf_client, manager, salesperson):
    sign_in_response = csrf_client.post(
        "/api/auth/login", {"email": MANAGER_EMAIL, "password": "test-password-123"}, format="json"
    )
    assert sign_in_response.status_code == 200
    response = csrf_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 403
    assert Lead.objects.count() == 0


def test_a_failure_while_writing_the_event_leaves_no_lead(manager_client, salesperson, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("history is down")

    monkeypatch.setattr("leads.services.write_event", fail)
    manager_client.raise_request_exception = False
    response = manager_client.post(
        "/api/leads", {"name": "Acme", "assignee": salesperson.pk}, format="json"
    )
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "server_error"
    assert Lead.objects.count() == 0


# --- reassign (US2.3) ----------------------------------------------------------------------


def reassign(client, lead_id, assignee):
    return client.post(f"/api/leads/{lead_id}/reassign", {"assignee": assignee}, format="json")


def test_reassignment_stores_the_new_owner_and_records_it_in_history(
    manager_client, manager, salesperson, other_salesperson
):
    lead = make_lead(salesperson)
    response = reassign(manager_client, lead.pk, other_salesperson.pk)
    assert response.status_code == 200
    assert response.json()["owner_id"] == other_salesperson.pk
    assert response.json()["owner_name"] == "Fake Salesperson Two"
    event = LeadEvent.objects.get(lead=lead)
    assert (event.event_type, event.actor_id) == ("REASSIGNED", manager.pk)
    assert event.detail == {"from": salesperson.pk, "to": other_salesperson.pk}


def test_reassignment_to_the_current_owner_returns_422_naming_assignee(manager_client, salesperson):
    lead = make_lead(salesperson)
    response = reassign(manager_client, lead.pk, salesperson.pk)
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["assignee"]


def test_a_refused_reassignment_writes_no_event(manager_client, salesperson):
    lead = make_lead(salesperson)
    reassign(manager_client, lead.pk, salesperson.pk)
    reassign(manager_client, lead.pk, "abc")
    assert LeadEvent.objects.count() == 0
    assert Lead.objects.get(pk=lead.pk).owner_id == salesperson.pk


def test_lead_with_no_planned_follow_ups_reassigns(manager_client, salesperson, other_salesperson):
    lead = make_lead(salesperson)
    assert reassign(manager_client, lead.pk, other_salesperson.pk).status_code == 200


def test_reassignment_to_a_manager_is_refused(manager_client, manager, salesperson):
    lead = make_lead(salesperson)
    response = reassign(manager_client, lead.pk, manager.pk)
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["assignee"]
    assert Lead.objects.get(pk=lead.pk).owner_id == salesperson.pk


def test_reassigning_a_missing_assignee_returns_422_naming_assignee(manager_client, salesperson):
    lead = make_lead(salesperson)
    response = manager_client.post(f"/api/leads/{lead.pk}/reassign", {}, format="json")
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["assignee"]


def test_salesperson_reassigning_returns_403(sales_client, salesperson, other_salesperson):
    lead = make_lead(salesperson)
    response = reassign(sales_client, lead.pk, other_salesperson.pk)
    assert response.status_code == 403
    assert Lead.objects.get(pk=lead.pk).owner_id == salesperson.pk
    assert LeadEvent.objects.count() == 0


def test_reassigning_without_signing_in_returns_401(client, salesperson, other_salesperson):
    lead = make_lead(salesperson)
    assert reassign(client, lead.pk, other_salesperson.pk).status_code == 401


@pytest.mark.parametrize("lead_id", ["999999", "abc"])
def test_reassigning_a_lead_that_does_not_exist_returns_404(manager_client, salesperson, lead_id):
    response = reassign(manager_client, lead_id, salesperson.pk)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db(transaction=True)
def test_two_reassignments_of_one_lead_give_one_change_and_the_second_sees_the_new_owner(
    manager, salesperson, other_salesperson
):
    lead = make_lead(salesperson)
    barrier = threading.Barrier(2)
    statuses = []

    def attempt():
        client = APIClient()
        sign_in(client, MANAGER_EMAIL)
        barrier.wait()
        statuses.append(reassign(client, lead.pk, other_salesperson.pk).status_code)
        connection.close()

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(statuses) == [200, 422]
    assert LeadEvent.objects.filter(lead=lead, event_type="REASSIGNED").count() == 1
    assert Lead.objects.get(pk=lead.pk).owner_id == other_salesperson.pk


# --- list and detail (US2.4) ---------------------------------------------------------------


def test_salesperson_sees_only_own_leads(sales_client, salesperson, other_salesperson):
    own = make_lead(salesperson, "Own")
    make_lead(other_salesperson, "Not mine")
    response = sales_client.get("/api/leads")
    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body["results"]] == [own.pk]
    assert (body["count"], body["page"], body["page_size"]) == (1, 1, 50)


def test_manager_sees_all_leads(manager_client, salesperson, other_salesperson):
    make_lead(salesperson)
    make_lead(other_salesperson)
    assert manager_client.get("/api/leads").json()["count"] == 2


def test_listing_leads_without_signing_in_returns_401(client):
    assert client.get("/api/leads").status_code == 401


def test_another_salespersons_lead_returns_404(sales_client, other_salesperson):
    lead = make_lead(other_salesperson)
    response = sales_client.get(f"/api/leads/{lead.pk}")
    assert response.status_code == 404
    assert "Not found" in response.json()["error"]["message"]


def test_a_manager_opens_any_lead_and_a_salesperson_opens_own(
    manager_client, salesperson, sales_client
):
    lead = make_lead(salesperson)
    assert sales_client.get(f"/api/leads/{lead.pk}").json()["owner_name"] == "Fake Salesperson One"
    assert manager_client.get(f"/api/leads/{lead.pk}").status_code == 200


@pytest.mark.parametrize("lead_id", ["999999", "abc"])
def test_opening_a_lead_that_does_not_exist_returns_404(manager_client, lead_id):
    assert manager_client.get(f"/api/leads/{lead_id}").status_code == 404


def test_opening_a_lead_without_signing_in_returns_401(client, salesperson):
    assert client.get(f"/api/leads/{make_lead(salesperson).pk}").status_code == 401


def test_a_lead_reassigned_to_me_appears_in_my_list(
    manager_client, client, salesperson, other_salesperson
):
    lead = make_lead(salesperson)
    reassign(manager_client, lead.pk, other_salesperson.pk)
    other = APIClient()
    sign_in(other, OTHER_SALES_EMAIL)
    assert [item["id"] for item in other.get("/api/leads").json()["results"]] == [lead.pk]


def test_a_lead_reassigned_away_from_me_leaves_my_list(manager, salesperson, other_salesperson):
    lead = make_lead(salesperson)
    mine = APIClient()
    sign_in(mine, SALES_EMAIL)
    assert mine.get("/api/leads").json()["count"] == 1
    boss = APIClient()
    sign_in(boss, MANAGER_EMAIL)
    reassign(boss, lead.pk, other_salesperson.pk)
    assert mine.get("/api/leads").json()["results"] == []
    assert mine.get(f"/api/leads/{lead.pk}").status_code == 404


@pytest.mark.parametrize("page", ["0", "-2", "abc", "1.5"])
def test_a_bad_page_returns_422_naming_page(manager_client, page):
    response = manager_client.get("/api/leads", {"page": page})
    assert response.status_code == 422
    assert list(response.json()["error"]["fields"]) == ["page"]


def test_a_page_past_the_end_returns_an_empty_page(manager_client, salesperson):
    make_lead(salesperson)
    body = manager_client.get("/api/leads", {"page": 9}).json()
    assert (body["results"], body["count"], body["page"]) == ([], 1, 9)


def test_with_120_leads_page_1_has_50_and_page_3_has_20_in_the_same_order_every_time(
    manager_client, salesperson
):
    Lead.objects.bulk_create([Lead(name=f"Lead {n}", owner=salesperson) for n in range(120)])
    first = manager_client.get("/api/leads", {"page": 1}).json()
    third = manager_client.get("/api/leads", {"page": 3}).json()
    again = manager_client.get("/api/leads", {"page": 1}).json()
    assert (len(first["results"]), len(third["results"]), third["count"]) == (50, 20, 120)
    ids = [item["id"] for item in first["results"]]
    assert ids == sorted(ids)
    assert ids == [item["id"] for item in again["results"]]


# --- salespeople (owner choice) ------------------------------------------------------------


def test_manager_gets_the_salespeople_as_owner_choices(
    manager_client, manager, salesperson, other_salesperson
):
    response = manager_client.get("/api/salespeople")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [salesperson.pk, other_salesperson.pk]
    assert set(response.json()[0]) == {"id", "full_name"}


def test_salesperson_asking_for_the_salespeople_returns_403(sales_client):
    assert sales_client.get("/api/salespeople").status_code == 403


def test_asking_for_the_salespeople_without_signing_in_returns_401(client):
    assert client.get("/api/salespeople").status_code == 401


# --- logs and errors -----------------------------------------------------------------------


def test_logs_hold_no_lead_name(manager_client, salesperson, caplog):
    secret_name = "Unique-Lead-Name-For-Log-Check"
    with caplog.at_level(logging.DEBUG):
        manager_client.post(
            "/api/leads", {"name": secret_name, "assignee": salesperson.pk}, format="json"
        )
        manager_client.post("/api/leads", {"name": secret_name}, format="json")
        manager_client.get("/api/leads")
    assert secret_name not in caplog.text


def test_an_unexpected_error_returns_a_generic_500_and_the_next_request_works(
    manager_client, monkeypatch
):
    manager_client.raise_request_exception = False
    monkeypatch.setattr("leads.views.queries.visible_leads", lambda user: 1 / 0)
    broken = manager_client.get("/api/leads")
    assert broken.status_code == 500
    assert broken.json()["error"]["message"] == "Something went wrong. Please try again."
    assert "ZeroDivisionError" not in broken.content.decode()
    monkeypatch.undo()
    assert manager_client.get("/api/leads").status_code == 200


# --- screens -------------------------------------------------------------------------------


def test_salesperson_is_not_offered_the_create_form(sales_client, salesperson):
    page = sales_client.get("/leads/").content.decode()
    assert 'data-testid="nav-create-lead"' not in page
    assert 'data-testid="create-lead-link"' not in page
    assert sales_client.get("/leads/new/")["Location"] == "/leads/"


def test_manager_is_offered_the_create_form_and_the_owner_choice(
    manager_client, salesperson, other_salesperson
):
    assert 'data-testid="create-lead-link"' in manager_client.get("/leads/").content.decode()
    form = manager_client.get("/leads/new/").content.decode()
    assert 'data-testid="lead-name"' in form
    assert "Fake Salesperson Two" in form
    assert "Fake Manager" not in form.split('data-testid="lead-owner"')[1]


def test_lead_list_page_shows_the_owner_name_in_unchanged_bangla(manager_client, salesperson):
    make_lead(salesperson, BANGLA_NAME)
    page = manager_client.get("/leads/").content.decode()
    assert BANGLA_NAME in page
    assert "Owner: Fake Salesperson One" in page


def test_lead_detail_page_shows_owner_and_dhaka_created_time(manager_client, salesperson):
    lead = make_lead(salesperson)
    page = manager_client.get(f"/leads/{lead.pk}/").content.decode()
    assert "Fake Salesperson One" in page
    assert "(Dhaka time)" in page
    assert 'data-testid="reassign-submit"' in page


def test_salesperson_detail_page_has_no_reassign_control_and_hides_other_leads(
    sales_client, salesperson, other_salesperson
):
    own = make_lead(salesperson)
    other = make_lead(other_salesperson)
    assert (
        'data-testid="reassign-submit"'
        not in sales_client.get(f"/leads/{own.pk}/").content.decode()
    )
    assert sales_client.get(f"/leads/{other.pk}/").status_code == 404


def test_lead_pages_redirect_to_login_when_signed_out(client, salesperson):
    lead = make_lead(salesperson)
    for path in ("/leads/", "/leads/new/", f"/leads/{lead.pk}/"):
        assert client.get(path)["Location"] == "/login/"


def test_lead_list_page_pages_by_50_and_ignores_a_bad_page(manager_client, salesperson):
    Lead.objects.bulk_create([Lead(name=f"Lead {n}", owner=salesperson) for n in range(60)])
    first = manager_client.get("/leads/").content.decode()
    assert first.count('data-testid="lead-item"') == 50
    assert 'data-testid="next-page"' in first
    second = manager_client.get("/leads/?page=2").content.decode()
    assert second.count('data-testid="lead-item"') == 10
    assert 'data-testid="previous-page"' in second
    bad = manager_client.get("/leads/?page=abc").content.decode()
    assert bad.count('data-testid="lead-item"') == 50


@override_settings(DEBUG=False)
def test_lead_detail_page_for_a_missing_lead_returns_404(manager_client):
    assert manager_client.get("/leads/999999/").status_code == 404


# --- search (AC1.5.5, NFR8): lead names and follow-up notes, Bangla and English ---------------

BANGLA_NOTE = "ক্রেতা বলেছেন নমুনা চাই"


_NOTE_SLOTS = iter(range(10_000))


def make_note(lead, owner, note):
    """A PLANNED follow-up with a note; each call takes a fresh slot so no two clash."""
    from datetime import UTC, datetime, timedelta

    from followups.models import FollowUp

    slot = next(_NOTE_SLOTS)
    return FollowUp.objects.create(
        lead=lead,
        owner=owner,
        kind="CALL",
        status="PLANNED",
        scheduled_at=datetime.now(UTC) + timedelta(days=400, minutes=slot),
        note=note,
    )


def names_in(response):
    return [row["name"] for row in response.json()["results"]]


def test_ac1_5_5_a_bangla_note_is_found_by_search_and_its_lead_is_listed(sales_client, salesperson):
    lead = make_lead(salesperson, name="Sample Fashion House")
    make_note(lead, salesperson, BANGLA_NOTE)
    make_lead(salesperson, name="Other Buyer")
    response = sales_client.get("/api/leads", {"q": "নমুনা"})
    assert response.status_code == 200
    assert names_in(response) == ["Sample Fashion House"]


def test_nfr8_a_bangla_lead_name_is_found_by_search(sales_client, salesperson):
    make_lead(salesperson, name=BANGLA_NAME)
    make_lead(salesperson, name="Acme Tees Buyer")
    response = sales_client.get("/api/leads", {"q": "ফ্যাশন"})
    assert response.status_code == 200
    assert names_in(response) == [BANGLA_NAME]


def test_ac1_5_5_an_english_note_is_found_regardless_of_case(sales_client, salesperson):
    lead = make_lead(salesperson, name="Acme Tees Buyer")
    make_note(lead, salesperson, "Wants a SAMPLE of the autumn range")
    response = sales_client.get("/api/leads", {"q": "sample"})
    assert response.status_code == 200
    assert names_in(response) == ["Acme Tees Buyer"]


def test_a_lead_with_two_matching_notes_is_listed_once(sales_client, salesperson):
    lead = make_lead(salesperson, name="Acme Tees Buyer")
    make_note(lead, salesperson, "sample one")
    make_note(lead, salesperson, "sample two")
    response = sales_client.get("/api/leads", {"q": "sample"})
    assert names_in(response) == ["Acme Tees Buyer"]


def test_a_search_with_no_match_lists_no_leads(sales_client, salesperson):
    make_lead(salesperson, name="Acme Tees Buyer")
    response = sales_client.get("/api/leads", {"q": "zzz-no-such-text"})
    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["results"] == []


def test_a_salesperson_search_never_returns_another_salespersons_lead(
    sales_client, salesperson, other_salesperson
):
    make_lead(salesperson, name="Shared Keyword Mine")
    make_lead(other_salesperson, name="Shared Keyword Theirs")
    response = sales_client.get("/api/leads", {"q": "shared keyword"})
    assert names_in(response) == ["Shared Keyword Mine"]


def test_a_manager_search_finds_leads_of_every_salesperson(
    manager_client, salesperson, other_salesperson
):
    make_lead(salesperson, name="Shared Keyword Mine")
    make_lead(other_salesperson, name="Shared Keyword Theirs")
    response = manager_client.get("/api/leads", {"q": "shared keyword"})
    assert sorted(names_in(response)) == ["Shared Keyword Mine", "Shared Keyword Theirs"]


def test_a_search_is_paged_fifty_per_page_in_id_order(sales_client, salesperson):
    for index in range(60):
        make_lead(salesperson, name=f"Paged Match {index:02d}")
    first = sales_client.get("/api/leads", {"q": "paged match", "page": 1}).json()
    second = sales_client.get("/api/leads", {"q": "paged match", "page": 2}).json()
    assert (first["count"], len(first["results"]), len(second["results"])) == (60, 50, 10)
    assert (
        names_in(sales_client.get("/api/leads", {"q": "paged match", "page": 2}))[0]
        == "Paged Match 50"
    )


def test_a_blank_search_lists_every_lead_as_before(sales_client, salesperson):
    make_lead(salesperson, name="Acme Tees Buyer")
    make_lead(salesperson, name="Second Buyer")
    response = sales_client.get("/api/leads", {"q": "   "})
    assert response.status_code == 200
    assert response.json()["count"] == 2


def test_a_search_over_200_characters_returns_422_naming_q(sales_client, salesperson):
    make_lead(salesperson, name="Acme Tees Buyer")
    response = sales_client.get("/api/leads", {"q": "x" * 201})
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert list(error["fields"]) == ["q"]


def test_a_search_of_exactly_200_characters_is_accepted(sales_client, salesperson):
    response = sales_client.get("/api/leads", {"q": "x" * 200})
    assert response.status_code == 200


def test_a_search_without_signing_in_returns_401(client, salesperson):
    response = client.get("/api/leads", {"q": "anything"})
    assert response.status_code == 401


def test_the_lead_list_page_search_filters_and_keeps_the_text_in_the_box(
    manager_client, salesperson
):
    make_lead(salesperson, name=BANGLA_NAME)
    make_lead(salesperson, name="Acme Tees Buyer")
    page = manager_client.get("/leads/", {"q": "ফ্যাশন"})
    body = page.content.decode()
    assert page.status_code == 200
    assert BANGLA_NAME in body
    assert "Acme Tees Buyer" not in body
    assert 'name="q"' in body and "ফ্যাশন" in body
