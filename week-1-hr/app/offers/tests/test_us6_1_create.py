"""US6.1 Create an offer from the right clauses: the Draft with the recruiter's salary inside the
job's current range and the job's type, the clauses for that type in catalogue order and frozen
into the offer, who may create, and the answers for signed-out visitors, unknown records, bad
input, a missing CSRF token and the read-only clause catalogue."""

import pytest

from applications.tests.support import STEPS, make_application
from core.tests.support import assert_error
from offers.tests.support import (
    LATER,
    SALARY_MAX,
    SALARY_MIN,
    application_offers_api,
    audit_entries,
    create_api,
    job_offers_api,
    job_with,
    letter_page,
    make_offer,
    patch_api,
    read_api,
    respond_api,
    send_api,
    withdraw_api,
)

PERMANENT_ONLY = {"Probation", "Provident fund"}
CONTRACT_ONLY = {"Contract term", "Renewal"}
# Common clauses by position, then the type's clauses by position (BR1.4).
PERMANENT_LETTER = ["Working hours", "দায়িত্ব", "Provident fund", "Probation"]
CONTRACT_LETTER = ["Working hours", "দায়িত্ব", "Contract term", "Renewal"]


def _offer_count():
    from offers.models import Offer

    return Offer.objects.count()


def _titles(body) -> list[str]:
    return [clause["title"] for clause in body["clauses"]]


def test_ac6_1_1_an_offer_for_a_permanent_job_is_a_draft_with_the_salary_and_the_jobs_type(
    recruiter, recruiter_csrf, applicant
):
    from offers.models import Offer

    response = create_api(recruiter_csrf, applicant.id, 50000)

    assert response.status_code == 201, response.content
    body = response.json()
    assert body["status"] == "draft"
    assert (body["salary"], body["employment_type"]) == (50000, "permanent")
    assert (body["expires_on"], body["sent_at"], body["snapshot_differs"]) == (None, None, False)
    assert body["application"]["id"] == applicant.id
    assert body["application"]["name"] == "নুসরাত জাহান"
    stored = Offer.objects.get(pk=body["id"])
    assert (stored.status, stored.salary, stored.created_by) == ("draft", 50000, recruiter)
    [entry] = audit_entries("offer.created")
    assert (entry.actor, entry.target_type, entry.target_id) == (recruiter, "offer", stored.id)
    assert entry.details == {
        "employment_type": "permanent",
        "snapshot_differs": False,
    }


@pytest.mark.parametrize("salary", [SALARY_MIN, SALARY_MAX])
def test_ac6_1_1_a_salary_at_either_end_of_the_jobs_range_is_accepted(
    recruiter_csrf, applicant, salary
):
    response = create_api(recruiter_csrf, applicant.id, salary)

    assert response.status_code == 201, response.content
    assert response.json()["salary"] == salary


def test_ac6_1_1_the_expiry_date_is_optional_and_kept_when_given(recruiter_csrf, applicant):
    response = create_api(recruiter_csrf, applicant.id, 50000, LATER)

    assert response.status_code == 201, response.content
    assert response.json()["expires_on"] == "2026-06-28"


@pytest.mark.parametrize("salary", [SALARY_MIN - 1, SALARY_MAX + 1])
def test_br1_3_a_salary_outside_the_jobs_current_range_answers_422_naming_salary(
    recruiter_csrf, applicant, salary
):
    response = create_api(recruiter_csrf, applicant.id, salary)

    body = assert_error(response, 422, "validation_error", "salary")
    assert "40,000 and 60,000 BDT" in body["fields"]["salary"][0]
    assert _offer_count() == 0
    assert audit_entries("offer.created") == []


def test_br1_3_the_range_is_the_jobs_current_one_not_the_snapshot(
    recruiter_csrf, applicant, open_job
):
    open_job.salary_min, open_job.salary_max = 45000, 65000
    open_job.save()

    assert_error(create_api(recruiter_csrf, applicant.id, 42000), 422, "validation_error", "salary")
    assert create_api(recruiter_csrf, applicant.id, 64000).status_code == 201


@pytest.mark.parametrize("salary", [None, "", "fifty thousand", 50000.5, -1])
def test_br1_3_a_missing_or_non_whole_or_negative_salary_answers_422_naming_salary(
    recruiter_csrf, applicant, salary
):
    response = create_api(recruiter_csrf, applicant.id, salary)

    assert_error(response, 422, "validation_error", "salary")
    assert _offer_count() == 0


def test_br1_3_a_salary_that_is_not_sent_answers_422_naming_salary(recruiter_csrf, applicant):
    assert_error(create_api(recruiter_csrf, applicant.id), 422, "validation_error", "salary")


@pytest.mark.parametrize("expires_on", ["14/06/2026", "2026-02-30", "tomorrow"])
def test_nfr1_13_an_expiry_date_that_is_not_an_iso_date_answers_422_naming_expires_on(
    recruiter_csrf, applicant, expires_on
):
    response = create_api(recruiter_csrf, applicant.id, 50000, expires_on)

    assert_error(response, 422, "validation_error", "expires_on")
    assert _offer_count() == 0


def test_ac6_1_2_an_offer_for_a_contract_job_has_no_permanent_only_clause(
    recruiter_csrf, offer_ready
):
    applicant = offer_ready(job_with(1, employment_type="contract"))

    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert body["employment_type"] == "contract"
    assert not PERMANENT_ONLY & set(_titles(body))
    assert _titles(body) == CONTRACT_LETTER


def test_ac6_1_3_an_offer_for_a_permanent_job_has_no_contract_only_clause(
    recruiter_csrf, applicant
):
    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert not CONTRACT_ONLY & set(_titles(body))


def test_ac6_1_8_a_permanent_letter_has_every_common_and_permanent_clause_in_catalogue_order(
    recruiter_csrf, applicant
):
    from offers.models import OfferClause

    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert _titles(body) == PERMANENT_LETTER
    assert [clause["position"] for clause in body["clauses"]] == [1, 2, 3, 4]
    stored = OfferClause.objects.filter(offer_id=body["id"]).order_by("position")
    assert [clause.title for clause in stored] == PERMANENT_LETTER
    assert all(clause.clause_id for clause in stored)


def test_ac6_1_5_editing_a_catalogue_clause_later_leaves_the_offers_letter_unchanged(
    recruiter_csrf, applicant
):
    from offers.models import Clause

    offer_id = create_api(recruiter_csrf, applicant.id, 50000).json()["id"]
    before = read_api(recruiter_csrf, offer_id).json()["clauses"]
    clause = Clause.objects.get(title="Working hours")
    clause.title, clause.body = "Edited hours", "Edited later in the catalogue."
    clause.save()

    assert read_api(recruiter_csrf, offer_id).json()["clauses"] == before
    letter = letter_page(recruiter_csrf, offer_id).content.decode()
    assert "Sunday to Thursday, 09:00 to 17:00 Dhaka time." in letter
    assert "Edited later in the catalogue." not in letter


@pytest.mark.parametrize("step", [step for step in STEPS if step != "offer"])
def test_ac6_1_4_creating_an_offer_for_an_applicant_not_at_offer_answers_409(
    recruiter_csrf, open_job, catalogue, step
):
    application = make_application(open_job, step)

    response = create_api(recruiter_csrf, application.id, 50000)

    body = assert_error(response, 409, "conflict")
    assert "Offer step" in body["message"]
    assert _offer_count() == 0
    assert audit_entries("offer.created") == []


def test_ac6_1_6_an_interviewer_who_tries_to_create_an_offer_gets_403(interviewer_csrf, applicant):
    assert_error(create_api(interviewer_csrf, applicant.id, 50000), 403, "forbidden")
    assert _offer_count() == 0


def test_ac6_1_7_an_applicant_with_no_offers_gets_an_empty_list(recruiter_csrf, applicant):
    response = application_offers_api(recruiter_csrf, applicant.id)

    assert response.status_code == 200, response.content
    assert response.json() == {"count": 0, "page": 1, "page_size": 20, "results": []}


def test_the_applicants_offers_are_listed_newest_first_with_their_clauses(
    recruiter, recruiter_csrf, applicant
):
    older = make_offer(applicant, recruiter, "declined")
    newer = make_offer(applicant, recruiter, "draft")

    body = application_offers_api(recruiter_csrf, applicant.id).json()

    assert [row["id"] for row in body["results"]] == [newer.id, older.id]
    assert body["results"][0]["application"]["job"]["title"] == "Backend Developer"


def test_an_offer_reads_back_with_its_warnings_and_clauses(recruiter_csrf, applicant):
    offer_id = create_api(recruiter_csrf, applicant.id, 50000).json()["id"]

    body = read_api(recruiter_csrf, offer_id).json()

    assert body["id"] == offer_id
    assert body["warnings"] == []
    assert _titles(body) == PERMANENT_LETTER
    assert set(body) == {
        "id",
        "application",
        "salary",
        "employment_type",
        "status",
        "expires_on",
        "sent_at",
        "responded_at",
        "withdrawn_at",
        "snapshot_differs",
        "warnings",
        "clauses",
        "created_at",
    }


# Every offer endpoint and page, with a body where the endpoint takes one (NFR5.29).
ENDPOINTS = [
    ("get", "/api/v1/applications/{application}/offers", None),
    ("post", "/api/v1/applications/{application}/offers", {"salary": 50000}),
    ("get", "/api/v1/offers", None),
    ("get", "/api/v1/offers/{offer}", None),
    ("patch", "/api/v1/offers/{offer}", {"expires_on": "2026-06-28"}),
    ("post", "/api/v1/offers/{offer}/send", {}),
    ("post", "/api/v1/offers/{offer}/response", {"response": "accepted"}),
    ("post", "/api/v1/offers/{offer}/withdraw", {"reason": "No longer needed."}),
    ("get", "/api/v1/clauses", None),
]
PAGES = ["/recruiter/offers", "/offers/{offer}/letter"]


@pytest.fixture
def ids(recruiter, applicant):
    return {"application": applicant.id, "offer": make_offer(applicant, recruiter).id}


@pytest.mark.parametrize(("method", "path", "body"), ENDPOINTS)
def test_nfr5_29_every_offer_endpoint_answers_401_when_signed_out(
    api_client, ids, method, path, body
):
    response = getattr(api_client, method)(path.format(**ids), body, format="json")

    assert_error(response, 401, "not_authenticated")


@pytest.mark.parametrize(("method", "path", "body"), ENDPOINTS)
def test_nfr5_29_every_offer_endpoint_answers_403_for_an_interviewer(
    interviewer_client, ids, method, path, body
):
    response = getattr(interviewer_client, method)(path.format(**ids), body, format="json")

    assert_error(response, 403, "forbidden")


@pytest.mark.parametrize("path", PAGES)
def test_nfr5_29_the_offer_pages_send_a_signed_out_visitor_to_sign_in_and_refuse_an_interviewer(
    client, interviewer_client, ids, path
):
    url = path.format(**ids)

    response = client.get(url)

    assert response.status_code == 302
    assert response["Location"].startswith("/login?next=")
    assert interviewer_client.get(url).status_code == 403


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [endpoint for endpoint in ENDPOINTS if "{offer}" in endpoint[1]],
)
def test_nfr5_29_an_unknown_offer_answers_404(recruiter_client, ids, method, path, body):
    url = path.format(application=ids["application"], offer=999999)

    assert_error(getattr(recruiter_client, method)(url, body, format="json"), 404, "not_found")


def test_nfr5_29_an_unknown_application_answers_404_on_create_and_list(recruiter_csrf, catalogue):
    assert_error(create_api(recruiter_csrf, 999999, 50000), 404, "not_found")
    assert_error(application_offers_api(recruiter_csrf, 999999), 404, "not_found")


WRITES = {
    "create": lambda client, ids: create_api(client, ids["application"], 50000, csrf=False),
    "patch": lambda client, ids: patch_api(
        client, ids["offer"], {"expires_on": "2026-06-28"}, csrf=False
    ),
    "send": lambda client, ids: send_api(client, ids["offer"], csrf=False),
    "response": lambda client, ids: respond_api(client, ids["offer"], "accepted", csrf=False),
    "withdraw": lambda client, ids: withdraw_api(client, ids["offer"], "Not needed.", csrf=False),
}


@pytest.mark.parametrize("write", list(WRITES))
def test_nfr5_30_a_write_without_a_csrf_token_answers_403_csrf_failed_and_changes_nothing(
    recruiter_csrf, ids, write
):
    from offers.models import Offer

    before = list(Offer.objects.order_by("id").values())

    assert_error(WRITES[write](recruiter_csrf, ids), 403, "csrf_failed")
    assert list(Offer.objects.order_by("id").values()) == before


@pytest.mark.parametrize("write", list(WRITES))
def test_nfr5_30_the_role_is_checked_before_the_csrf_token(interviewer_csrf, ids, write):
    assert_error(WRITES[write](interviewer_csrf, ids), 403, "forbidden")


def test_nfr5_32_the_clause_catalogue_is_listed_by_group_and_position(recruiter_csrf, catalogue):
    response = recruiter_csrf.get("/api/v1/clauses")

    assert response.status_code == 200, response.content
    rows = response.json()["results"]
    assert [(row["group"], row["title"]) for row in rows] == [
        ("common", "Working hours"),
        ("common", "দায়িত্ব"),
        ("permanent", "Provident fund"),
        ("permanent", "Probation"),
        ("contract", "Contract term"),
        ("contract", "Renewal"),
    ]
    assert set(rows[0]) == {"id", "group", "title", "body", "position"}


@pytest.mark.parametrize("method", ["post", "patch", "delete", "put"])
def test_nfr5_32_the_clause_catalogue_cannot_be_changed_over_the_api(
    recruiter_client, catalogue, method
):
    from offers.models import Clause

    response = getattr(recruiter_client, method)("/api/v1/clauses", {"title": "x"}, format="json")

    assert_error(response, 405, "method_not_allowed")
    assert Clause.objects.count() == len(catalogue)


def test_nfr5_32_a_single_clause_has_no_address_to_change_it(recruiter_client, catalogue):
    assert recruiter_client.delete(f"/api/v1/clauses/{catalogue[0].id}").status_code == 404


def test_the_job_offers_list_needs_no_job_and_then_lists_every_offer(
    recruiter, recruiter_csrf, applicant
):
    make_offer(applicant, recruiter)

    assert job_offers_api(recruiter_csrf).json()["count"] == 1
