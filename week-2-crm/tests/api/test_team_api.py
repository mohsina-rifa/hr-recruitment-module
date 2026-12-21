"""Team endpoint over HTTP: GET /api/team (BR5.1 to BR5.6; US5.1, US5.2).

Each endpoint is called once with good input and once with bad input, and the status code and
the body are checked. The window and the Overdue date come from the same Dhaka helpers the
service uses, so the tests hold on any day they run.
"""

from datetime import UTC, datetime, time, timedelta

import pytest
from rest_framework.test import APIClient

from accounts.models import Role
from domain_shared.time_core import dhaka_day_bounds, dhaka_to_utc_minute, dhaka_today, week_window
from followups.models import FollowUp, FollowUpKind, FollowUpStatus
from leads.models import Lead
from tests.api.conftest import PASSWORD, create_user, sign_in

pytestmark = pytest.mark.django_db

TEAM = "/api/team"


@pytest.fixture
def manager_client(manager):
    client = APIClient()
    sign_in(client, manager.email, PASSWORD)
    return client


@pytest.fixture
def salesperson_client(salesperson):
    client = APIClient()
    sign_in(client, salesperson.email, PASSWORD)
    return client


def _row(body, user):
    return next(row for row in body["results"] if row["user_id"] == user.pk)


def _follow_up(lead, owner, scheduled_at, status=FollowUpStatus.PLANNED, completed_at=None):
    """A follow-up row. A terminal status is set in the same update as completed_at, so the
    guard trigger sees the row as PLANNED before the change (BR5.12)."""
    row = FollowUp.objects.create(
        lead=lead,
        owner=owner,
        kind=FollowUpKind.CALL,
        scheduled_at=scheduled_at,
        note="Fake note",
    )
    if status != FollowUpStatus.PLANNED:
        FollowUp.objects.filter(pk=row.pk).update(
            status=status,
            outcome="Fake outcome" if status == FollowUpStatus.DONE else "",
            reason="Fake reason" if status == FollowUpStatus.CANCELLED else "",
            completed_at=completed_at,
        )
    return row


@pytest.fixture
def lead(salesperson):
    return Lead.objects.create(name="Team lead", owner=salesperson)


@pytest.fixture
def week():
    today = dhaka_today()
    start, end = week_window(today)
    return today, start, end


def test_ac511_a_manager_gets_200_and_the_team_shape(manager_client, salesperson):
    response = manager_client.get(TEAM)
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 50
    assert body["dhaka_today"] == dhaka_today().isoformat()
    assert _row(body, salesperson) == {
        "user_id": salesperson.pk,
        "name": "Fake Salesperson One",
        "overdue": 0,
        "done_this_week": 0,
    }


def test_ac513_a_salesperson_gets_403_on_the_team(salesperson_client):
    response = salesperson_client.get(TEAM)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_br51_no_sign_in_gets_401(client):
    response = client.get(TEAM)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


@pytest.mark.parametrize("raw", ["0", "abc", "-2"])
def test_ac515_a_bad_page_gives_422_naming_page(manager_client, raw):
    response = manager_client.get(TEAM, {"page": raw})
    assert response.status_code == 422
    assert set(response.json()["error"]["fields"]) == {"page"}


def test_ac511_a_page_past_the_last_returns_an_empty_list(manager_client):
    response = manager_client.get(TEAM, {"page": 9})
    assert response.status_code == 200
    assert response.json()["results"] == []


def test_ac511_the_team_is_paged_50_per_page_in_id_order(manager_client):
    for index in range(120):
        create_user(f"team{index}@example.test", Role.SALESPERSON, f"Fake Member {index}")
    first = manager_client.get(TEAM).json()
    second = manager_client.get(TEAM, {"page": 2}).json()
    third = manager_client.get(TEAM, {"page": 3}).json()
    assert len(first["results"]) == 50
    assert len(second["results"]) == 50
    assert len(third["results"]) == 20  # 120 salespeople: 50, 50, then 20 on page 3 (P5.1)
    ids = [row["user_id"] for row in first["results"] + second["results"] + third["results"]]
    assert ids == sorted(ids)
    assert manager_client.get(TEAM, {"page": 3}).json()["results"] == third["results"]


def test_ac511_an_empty_team_gives_an_empty_list(manager_client):
    # The manager fixture alone: no salesperson exists, so the list is empty, not an error.
    response = manager_client.get(TEAM)
    assert response.status_code == 200
    assert response.json()["results"] == []


def test_ac511_overdue_counts_only_planned_rows_before_today(manager_client, salesperson, lead):
    today = dhaka_today()
    day_start, _ = dhaka_day_bounds(today)
    yesterday = day_start - timedelta(hours=1)  # Dhaka yesterday, 23:00
    _follow_up(lead, salesperson, yesterday)
    _follow_up(lead, salesperson, yesterday - timedelta(days=1))
    future = dhaka_to_utc_minute(today + timedelta(days=3), time(10, 0))
    _follow_up(lead, salesperson, future)
    _follow_up(
        lead,
        salesperson,
        yesterday - timedelta(days=2),
        FollowUpStatus.CANCELLED,
        completed_at=yesterday,
    )
    body = manager_client.get(TEAM).json()
    assert _row(body, salesperson)["overdue"] == 2


def test_br53_a_done_overdue_row_is_not_counted_as_overdue(manager_client, salesperson, lead):
    day_start, _ = dhaka_day_bounds(dhaka_today())
    _follow_up(
        lead,
        salesperson,
        day_start - timedelta(hours=1),
        FollowUpStatus.DONE,
        completed_at=day_start,
    )
    assert _row(manager_client.get(TEAM).json(), salesperson)["overdue"] == 0


def test_ac522_a_done_completed_at_sunday_0000_dhaka_is_counted(
    manager_client, salesperson, lead, week
):
    _, start, _ = week
    _follow_up(lead, salesperson, start - timedelta(days=1), FollowUpStatus.DONE, start)
    assert _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"] == 1


def test_ac523_a_done_completed_at_the_next_sunday_0000_dhaka_is_not_counted(
    manager_client, salesperson, lead, week
):
    _, start, end = week
    _follow_up(lead, salesperson, start, FollowUpStatus.DONE, end)
    assert _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"] == 0


def test_ac524_a_done_completed_on_a_saturday_inside_the_week_is_counted(
    manager_client, salesperson, lead, week
):
    _, start, end = week
    saturday = end - timedelta(hours=2)
    _follow_up(lead, salesperson, start, FollowUpStatus.DONE, saturday)
    assert _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"] == 1


def test_ac525_a_done_planned_in_the_window_but_completed_after_it_is_not_counted(
    manager_client, salesperson, lead, week
):
    _, start, end = week
    _follow_up(
        lead, salesperson, start + timedelta(days=1), FollowUpStatus.DONE, end + timedelta(hours=1)
    )
    assert _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"] == 0


def test_r57_a_done_recorded_after_a_read_is_counted_on_the_next_read(
    manager_client, salesperson_client, salesperson, lead
):
    today = dhaka_today()
    row = _follow_up(lead, salesperson, dhaka_to_utc_minute(today + timedelta(days=2), time(9, 0)))
    before = _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"]
    response = salesperson_client.post(
        f"/api/follow-ups/{row.pk}/done", {"outcome": "Agreed"}, format="json"
    )
    assert response.status_code == 200
    after = _row(manager_client.get(TEAM).json(), salesperson)["done_this_week"]
    assert after == before + 1


def test_br55_the_counts_are_per_salesperson_and_never_mix(
    manager_client, salesperson, other_salesperson, lead, week
):
    _, start, _ = week
    _follow_up(lead, salesperson, start, FollowUpStatus.DONE, start + timedelta(hours=1))
    body = manager_client.get(TEAM).json()
    assert _row(body, other_salesperson)["done_this_week"] == 0
    assert _row(body, salesperson)["done_this_week"] == 1


def test_ac511_bangla_names_are_returned_unchanged(manager_client):
    create_user("bangla-team@example.test", Role.SALESPERSON, "ফাতেমা আক্তার")
    names = [row["name"] for row in manager_client.get(TEAM).json()["results"]]
    assert "ফাতেমা আক্তার" in names


def test_ac511_the_week_window_is_sent_in_dhaka_time(manager_client, week):
    _, start, end = week
    body = manager_client.get(TEAM).json()
    assert body["week"]["start"].endswith("+06:00")
    assert body["week"]["end"].endswith("+06:00")
    assert datetime.fromisoformat(body["week"]["start"]).astimezone(UTC) == start
    assert datetime.fromisoformat(body["week"]["end"]).astimezone(UTC) == end
