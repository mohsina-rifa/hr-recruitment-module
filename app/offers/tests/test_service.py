"""OfferService beyond the API scenarios: the audit details of every action, the log lines, a
failing audit write rolling the change back, withdraw_open_offer's logging inside a move, the
query counts, the constraints in the migration and the database, the answer's fields, and the
screens never inserting HTML."""

import json
import logging
from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings
from django.db import connection
from django.test.utils import CaptureQueriesContext

from applications.services import PipelineService
from applications.tests.support import make_application
from applications.tests.support import reloaded as reloaded_application
from audit import services as audit_services
from core.tests.support import FROZEN_NOW, log_lines
from offers import services
from offers.services import OfferService
from offers.tests.support import (
    LATER,
    TODAY,
    audit_entries,
    create_api,
    make_offer,
    reloaded,
    send_api,
    withdraw_api,
)

BANGLA_REASON = "প্রার্থী অন্য প্রতিষ্ঠানে যোগ দিয়েছেন।"
SALARY = 51234
ANSWER_FIELDS = {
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


def _failing_audit(action):
    """audit.record that raises for one action and records every other one as usual."""
    real_record = audit_services.record

    def record(actor, name, target, details):
        if name == action:
            raise RuntimeError("audit failed")
        return real_record(actor, name, target, details)

    return mock.patch.object(audit_services, "record", side_effect=record)


# Audit entries: who, which offer, and the changes (NFR6.14, BR9.1).


def test_nfr6_14_each_offer_action_is_audited_with_its_own_details(recruiter, applicant):
    offer = OfferService.create(applicant.id, recruiter, FROZEN_NOW, {"salary": SALARY})
    OfferService.update_expiry(offer.id, recruiter, FROZEN_NOW, {"expires_on": "2026-06-28"})
    OfferService.send(offer.id, recruiter, FROZEN_NOW)
    OfferService.respond(offer.id, recruiter, FROZEN_NOW, {"response": "accepted"})
    OfferService.withdraw(offer.id, recruiter, FROZEN_NOW, {"reason": BANGLA_REASON})

    from audit.models import AuditEntry

    entries = AuditEntry.objects.filter(target_type="offer", target_id=offer.id).order_by("id")
    assert [(entry.action, entry.details) for entry in entries] == [
        (
            "offer.created",
            {"employment_type": "permanent", "snapshot_differs": False},
        ),
        ("offer.updated", {"expires_on": {"before": None, "after": "2026-06-28"}}),
        ("offer.sent", {"expires_on": "2026-06-28"}),
        ("offer.responded", {"response": "accepted"}),
        ("offer.withdrawn", {"reason": BANGLA_REASON}),
    ]
    assert {entry.actor for entry in entries} == {recruiter}


def test_nfr6_14_a_lapsed_offer_is_audited_expired_with_no_details(recruiter, applicant):
    offer = make_offer(applicant, recruiter, "sent", expires_on=TODAY)
    later = FROZEN_NOW.replace(day=15)

    with pytest.raises(Exception, match="expired"):
        OfferService.respond(offer.id, recruiter, later, {"response": "accepted"})

    [entry] = audit_entries("offer.expired")
    assert (entry.target_id, entry.details, entry.actor) == (offer.id, {}, recruiter)


def test_br8_1_the_pipeline_withdrawal_is_audited_by_pipeline(recruiter, applicant):
    offer = make_offer(applicant, recruiter, "sent")

    PipelineService.move(applicant.id, recruiter, FROZEN_NOW, "rejected", "Not a fit.", 2)

    [entry] = audit_entries("offer.withdrawn")
    assert (entry.target_id, entry.details) == (offer.id, {"by_pipeline": True})
    assert reloaded(offer).withdrawn_at == FROZEN_NOW


# A failing audit write leaves nothing changed (NFR12.18).


def test_nfr12_18_a_failing_audit_on_create_leaves_no_offer_and_no_clauses(recruiter, applicant):
    from offers.models import Offer, OfferClause

    with _failing_audit("offer.created"), pytest.raises(RuntimeError):
        OfferService.create(applicant.id, recruiter, FROZEN_NOW, {"salary": SALARY})

    assert (Offer.objects.count(), OfferClause.objects.count()) == (0, 0)


def test_nfr12_18_a_failing_audit_on_send_leaves_the_offer_a_draft(recruiter, applicant):
    offer = make_offer(applicant, recruiter, expires_on=LATER)

    with _failing_audit("offer.sent"), pytest.raises(RuntimeError):
        OfferService.send(offer.id, recruiter, FROZEN_NOW)

    assert (reloaded(offer).status, reloaded(offer).sent_at) == ("draft", None)


@pytest.mark.parametrize(
    ("action", "call"),
    [
        (
            "offer.updated",
            lambda o, r: OfferService.update_expiry(o, r, FROZEN_NOW, {"expires_on": None}),
        ),
        ("offer.withdrawn", lambda o, r: OfferService.withdraw(o, r, FROZEN_NOW, {"reason": "x"})),
    ],
)
def test_nfr12_18_a_failing_audit_on_an_expiry_change_or_withdrawal_changes_nothing(
    recruiter, applicant, action, call
):
    offer = make_offer(applicant, recruiter, expires_on=LATER)

    with _failing_audit(action), pytest.raises(RuntimeError):
        call(offer.id, recruiter)

    stored = reloaded(offer)
    assert (stored.status, stored.expires_on, stored.withdrawn_at) == ("draft", LATER, None)


def test_nfr12_18_a_failing_audit_on_a_response_leaves_the_offer_sent(recruiter, applicant):
    offer = make_offer(applicant, recruiter, "sent")

    with _failing_audit("offer.responded"), pytest.raises(RuntimeError):
        OfferService.respond(offer.id, recruiter, FROZEN_NOW, {"response": "declined"})

    assert (reloaded(offer).status, reloaded(offer).responded_at) == ("sent", None)


# Log lines: ids and the result only, never a name, salary or reason (NFR6.13).


def test_nfr6_13_log_lines_carry_ids_and_results_but_no_names_salaries_or_reasons(
    recruiter_csrf, recruiter, applicant, caplog
):
    with caplog.at_level(logging.INFO, logger="offers.service"):
        offer_id = create_api(recruiter_csrf, applicant.id, SALARY).json()["id"]
        create_api(recruiter_csrf, applicant.id, SALARY)
        create_api(recruiter_csrf, applicant.id, 1)
        withdraw_api(recruiter_csrf, offer_id, BANGLA_REASON)
        withdraw_api(recruiter_csrf, offer_id, BANGLA_REASON)
        send_api(recruiter_csrf, 999999)
        send_api(recruiter_csrf, offer_id, csrf=False)

    lines = log_lines(caplog, "offers.service")
    assert [(line["message"], line["result"]) for line in lines] == [
        ("offer.create", "ok"),
        ("offer.create", "open_offer_exists"),
        ("offer.create", "invalid"),
        ("offer.withdraw", "ok"),
        ("offer.withdraw", "conflict"),
        ("offer.send", "not_found"),
        ("offer.send", "csrf_failed"),
    ]
    assert (lines[0]["offer_id"], lines[0]["application_id"], lines[0]["actor_id"]) == (
        offer_id,
        applicant.id,
        recruiter.id,
    )
    text = json.dumps(lines, ensure_ascii=False)
    for private in ("নুসরাত জাহান", str(SALARY), BANGLA_REASON, '"salary"', '"reason"'):
        assert private not in text


def test_nfr6_13_the_pipeline_withdrawal_is_logged_with_ids_only_once_the_move_commits(
    recruiter, applicant, caplog, django_capture_on_commit_callbacks
):
    offer = make_offer(applicant, recruiter, "sent")

    with (
        caplog.at_level(logging.INFO, logger="offers.service"),
        django_capture_on_commit_callbacks(execute=True),
    ):
        PipelineService.move(applicant.id, recruiter, FROZEN_NOW, "rejected", BANGLA_REASON, 2)

    [line] = log_lines(caplog, "offers.service")
    assert (line["message"], line["result"]) == ("offer.withdraw", "ok")
    assert (line["offer_id"], line["application_id"], line["actor_id"]) == (
        offer.id,
        applicant.id,
        recruiter.id,
    )
    assert BANGLA_REASON not in json.dumps(line, ensure_ascii=False)


def test_ac6_10_6_a_rolled_back_move_writes_no_offer_withdraw_ok_log_line(
    recruiter, applicant, caplog, django_capture_on_commit_callbacks
):
    offer = make_offer(applicant, recruiter, "sent")

    with (
        caplog.at_level(logging.INFO, logger="offers.service"),
        django_capture_on_commit_callbacks(execute=True),
        _failing_audit("application.moved"),
        pytest.raises(RuntimeError),
    ):
        PipelineService.move(applicant.id, recruiter, FROZEN_NOW, "rejected", "Not a fit.", 2)

    assert log_lines(caplog, "offers.service") == []
    assert reloaded(offer).status == "sent"
    assert reloaded_application(applicant).step == "offer"


def test_result_of_names_an_unknown_error_server_error():
    assert services.result_of(RuntimeError("boom")) == "server_error"


# Query counts (NFR9.8, NFR9.9).


def _queries(client, url) -> int:
    with CaptureQueriesContext(connection) as queries:
        assert client.get(url).status_code == 200
    return len(queries)


def _fill(job, recruiter, count):
    """`count` withdrawn offers on `job`, each for its own applicant at Offer."""
    for _ in range(count):
        make_offer(make_application(job, "offer"), recruiter, "withdrawn")


@pytest.mark.parametrize("path", ["/api/v1/offers?job={job}", "/recruiter/offers?job={job}"])
def test_nfr9_8_the_job_offers_list_uses_as_many_queries_for_20_rows_as_for_1(
    recruiter_csrf, recruiter, open_job, catalogue, path
):
    url = path.format(job=open_job.id)
    _fill(open_job, recruiter, 1)
    one_row = _queries(recruiter_csrf, url)
    _fill(open_job, recruiter, 19)

    assert _queries(recruiter_csrf, url) == one_row


def test_nfr9_8_an_applicants_offers_list_uses_as_many_queries_for_20_rows_as_for_1(
    recruiter_csrf, recruiter, applicant
):
    url = f"/api/v1/applications/{applicant.id}/offers"
    make_offer(applicant, recruiter, "withdrawn")
    one_row = _queries(recruiter_csrf, url)
    for _ in range(19):
        make_offer(applicant, recruiter, "withdrawn")

    assert _queries(recruiter_csrf, url) == one_row


def test_nfr9_9_the_reserved_count_is_one_query_whatever_the_number_of_offers(recruiter, open_job):
    from offers.selectors import reserved_count

    for status in ("sent", "accepted", "draft"):
        make_offer(make_application(open_job, "offer"), recruiter, status)

    with CaptureQueriesContext(connection) as queries:
        assert reserved_count(open_job.id, FROZEN_NOW) == 2

    assert len(queries) == 1


# Constraints (NFR7.18, entities.md).


def test_nfr7_18_both_offer_constraints_are_in_the_migration():
    migration = Path(settings.BASE_DIR, "offers/migrations/0001_initial.py").read_text()

    for name in ("one_open_offer", "offer_salary_not_negative"):
        assert f'name="{name}"' in migration


@pytest.mark.django_db
def test_nfr7_18_the_database_holds_both_offer_constraints():
    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(cursor, "offers_offer")

    assert {"one_open_offer", "offer_salary_not_negative"} <= set(constraints)


def test_a_negative_salary_stored_directly_is_refused_by_the_check(recruiter, applicant):
    from django.db import IntegrityError, transaction

    with pytest.raises(IntegrityError), transaction.atomic():
        make_offer(applicant, recruiter, salary=-1)


def test_the_check_constraint_answers_422_naming_salary():
    from core.errors import CHECK_FIELDS

    assert CHECK_FIELDS["offer_salary_not_negative"] == "salary"


# The answer's fields and markup shown as text (NFR5.31).


def test_the_offer_answer_has_exactly_its_documented_fields(recruiter_csrf, applicant):
    body = create_api(recruiter_csrf, applicant.id, SALARY).json()

    assert set(body) == ANSWER_FIELDS
    assert set(body["application"]) == {"id", "name", "step", "job"}
    assert set(body["clauses"][0]) == {"id", "title", "body", "position"}


def test_nfr5_31_the_offer_screens_never_insert_html():
    base = Path(settings.BASE_DIR)
    templates = [
        base / "templates/recruiter/offers.html",
        base / "templates/recruiter/offers_dialog.html",
        base / "templates/recruiter/offers_table.html",
        base / "templates/recruiter/offer_step_actions.html",
        base / "templates/offers/letter.html",
    ]
    scripts = [base / "static/js/offers-panel.js", base / "static/js/offers-page.js"]
    for template in templates:
        text = template.read_text()
        assert "x-html" not in text
        assert "|safe" not in text
    for script in scripts:
        assert "innerHTML" not in script.read_text()
