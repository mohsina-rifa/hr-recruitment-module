"""History and team screens over HTTP: each page renders for the right role (US5.1 to US5.3).

These check the HTML pages, not the API. The history screen is the one the end-to-end test opens.
"""

import pytest
from rest_framework.test import APIClient

from accounts.models import Role
from history.models import EventType, LeadEvent
from leads.models import Lead
from tests.api.conftest import PASSWORD, create_user, sign_in

pytestmark = pytest.mark.django_db


def _client_for(user):
    client = APIClient()
    sign_in(client, user.email, PASSWORD)
    return client


@pytest.fixture
def lead(salesperson):
    created = Lead.objects.create(name="Page lead", owner=salesperson)
    LeadEvent.objects.create(
        lead=created,
        actor=salesperson,
        event_type=EventType.CREATED,
        detail={"owner_id": salesperson.pk},
    )
    return created


def test_ac531_the_owner_sees_the_history_screen_with_its_entries(salesperson, lead):
    response = _client_for(salesperson).get(f"/leads/{lead.pk}/history/")
    assert response.status_code == 200
    body = response.content.decode()
    assert 'data-testid="history-entry"' in body
    assert "CREATED" in body
    assert "Dhaka time" in body


def test_ac535_a_manager_sees_any_lead_history_screen(manager, lead):
    response = _client_for(manager).get(f"/leads/{lead.pk}/history/")
    assert response.status_code == 200


def test_ac535_another_salesperson_gets_404_on_the_history_screen(other_salesperson, lead):
    response = _client_for(other_salesperson).get(f"/leads/{lead.pk}/history/")
    assert response.status_code == 404


def test_ac535_a_missing_lead_gets_404_on_the_history_screen(manager):
    response = _client_for(manager).get("/leads/999999/history/")
    assert response.status_code == 404


def test_ac535_a_bad_page_on_the_history_screen_falls_back_to_page_one(salesperson, lead):
    response = _client_for(salesperson).get(f"/leads/{lead.pk}/history/", {"page": "abc"})
    assert response.status_code == 200
    assert response.context["history"]["page"] == 1


def test_br57_no_sign_in_on_the_history_screen_goes_to_login(lead):
    response = APIClient().get(f"/leads/{lead.pk}/history/")
    assert response.status_code == 302
    assert response["Location"] == "/login/"


def test_ac511_a_manager_sees_the_team_screen(manager, salesperson):
    create_user("screen-team@example.test", Role.SALESPERSON, "Fake Team Member")
    response = _client_for(manager).get("/team/")
    assert response.status_code == 200
    assert 'data-testid="team-row"' in response.content.decode()


def test_ac513_a_salesperson_gets_403_on_the_team_screen(salesperson):
    response = _client_for(salesperson).get("/team/")
    assert response.status_code == 403


def test_ac511_a_bad_page_on_the_team_screen_falls_back_to_page_one(manager):
    response = _client_for(manager).get("/team/", {"page": "0"})
    assert response.status_code == 200
    assert response.context["team"]["page"] == 1


def test_br51_no_sign_in_on_the_team_screen_goes_to_login():
    response = APIClient().get("/team/")
    assert response.status_code == 302
    assert response["Location"] == "/login/"
