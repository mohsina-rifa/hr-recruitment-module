"""PipelineService beyond the API scenarios: version and rejected_from, the audit entry, the
gates and side effects with their rollback, the log lines, the list's query count, the real
hired_count and the escaping of names on the page."""

import json
import logging
from pathlib import Path
from unittest import mock

import pytest
from django.conf import settings
from django.db import connection
from django.test.utils import CaptureQueriesContext

from applications.services import ApplyService, PipelineService
from applications.tests.support import (
    BANGLA_REASON,
    NUSRAT,
    apply_api,
    event_count,
    make_application,
    move_api,
    reloaded,
    upload,
)
from core.errors import Conflict
from core.tests.support import FROZEN_NOW, assert_error, log_lines

CANCEL = "interviews.services.cancel_scheduled"
WITHDRAW = "offers.services.withdraw_open_offer"


def _move(application, actor, to_step, reason="", version=None):
    version = application.version if version is None else version
    return PipelineService.move(application.id, actor, FROZEN_NOW, to_step, reason, version)


def test_br2_4_a_move_raises_the_version_by_exactly_one_each_time(recruiter, open_job):
    application = make_application(open_job)

    moved = _move(application, recruiter, "screening")
    moved = _move(moved, recruiter, "interview")

    assert moved.version == reloaded(application).version == 3


def test_br1_6_rejecting_sets_rejected_from_and_undoing_clears_it(recruiter, open_job):
    application = make_application(open_job, "interview")

    rejected = _move(application, recruiter, "rejected")
    assert (rejected.step, rejected.rejected_from) == ("rejected", "interview")

    undone = _move(rejected, recruiter, "interview", "Rejected by mistake.")
    assert (undone.step, undone.rejected_from) == ("interview", "")


def test_nfr6_10_the_audit_entry_holds_the_steps_only(recruiter, open_job):
    from audit.models import AuditEntry

    application = make_application(open_job, "screening", full_name="নুসরাত জাহান")

    _move(application, recruiter, "applied", BANGLA_REASON)

    entry = AuditEntry.objects.get(action="application.moved")
    assert (entry.actor, entry.target_type, entry.target_id) == (
        recruiter,
        "application",
        application.id,
    )
    assert entry.details == {"step": {"from": "screening", "to": "applied"}}


def test_the_seed_and_other_callers_get_the_reason_cleaned_too(recruiter, open_job):
    from applications.models import PipelineEvent

    application = make_application(open_job, "screening")

    _move(application, recruiter, "applied", "  Wrong step.  ")

    assert PipelineEvent.objects.get().reason == "Wrong step."


@pytest.mark.parametrize(
    ("step", "rejected_from", "to_step", "cancels", "withdraws"),
    [
        ("applied", "", "screening", False, False),
        ("screening", "", "interview", False, False),
        ("interview", "", "screening", True, False),
        ("interview", "", "rejected", True, True),
        ("interview", "", "withdrawn", True, True),
        ("screening", "", "rejected", False, True),
        ("offer", "", "interview", False, True),
        ("offer", "", "withdrawn", False, True),
        ("rejected", "interview", "interview", False, False),
    ],
)
def test_br5_2_the_side_effects_run_for_the_right_moves(
    recruiter, open_job, step, rejected_from, to_step, cancels, withdraws
):
    application = make_application(open_job, step, rejected_from=rejected_from)

    with mock.patch(CANCEL, return_value=0) as cancel, mock.patch(WITHDRAW) as withdraw:
        _move(application, recruiter, to_step, "A reason.")

    assert cancel.called is cancels
    assert withdraw.called is withdraws
    for effect in (cancel, withdraw):
        if effect.called:
            effect.assert_called_once_with(application.id, recruiter, FROZEN_NOW)


def test_br5_2_a_failing_side_effect_rolls_back_step_version_history_and_audit(recruiter, open_job):
    from audit.models import AuditEntry

    application = make_application(open_job, "interview")

    with (
        mock.patch(WITHDRAW, side_effect=RuntimeError("offers failed")),
        pytest.raises(RuntimeError),
    ):
        _move(application, recruiter, "rejected")

    assert (reloaded(application).step, reloaded(application).version) == ("interview", 1)
    assert reloaded(application).rejected_from == ""
    assert event_count(application) == 0
    assert not AuditEntry.objects.filter(action="application.moved").exists()


@pytest.mark.parametrize(
    ("step", "to_step", "gate"),
    [
        ("interview", "offer", "interviews.selectors.has_completed_interview"),
        ("offer", "hired", "offers.selectors.has_accepted_offer"),
    ],
)
def test_br1_8_the_pipeline_asks_the_gate_and_moves_once_it_answers_true(
    recruiter, open_job, step, to_step, gate
):
    application = make_application(open_job, step)

    with mock.patch(gate, return_value=True) as check:
        moved = _move(application, recruiter, to_step)

    check.assert_called_once_with(application.id)
    assert moved.step == to_step


# The interview checks are real since u5 and the offer checks since u6; their scenarios are in
# app/interviews/tests and app/offers/tests. A hired applicant's Accepted offer counts once.
def test_nfr12_22_the_offer_checks_and_both_counts_reflect_real_offers(recruiter, open_job):
    from jobs.services import committed_openings
    from offers import selectors as offer_selectors
    from offers import services as offer_services
    from offers.tests.support import make_offer

    hired = make_application(open_job, "hired")
    make_offer(hired, recruiter, "accepted")
    waiting = make_application(open_job, "offer")
    make_offer(waiting, recruiter, "sent")

    assert committed_openings(open_job.id, FROZEN_NOW) == (1, 1)
    assert offer_selectors.has_accepted_offer(hired.id) is True
    assert offer_selectors.has_accepted_offer(waiting.id) is False
    assert offer_services.withdraw_open_offer(waiting.id, recruiter, FROZEN_NOW) is True
    assert committed_openings(open_job.id, FROZEN_NOW) == (1, 0)


def test_nfr6_8_move_log_lines_carry_ids_steps_and_result_but_no_personal_data(
    recruiter_csrf, recruiter, open_job, caplog
):
    application = make_application(open_job, "screening", full_name="নুসরাত জাহান", email=NUSRAT)

    with caplog.at_level(logging.INFO, logger="applications.pipeline"):
        move_api(recruiter_csrf, application.id, "applied", BANGLA_REASON, 1)
        move_api(recruiter_csrf, application.id, "applied", BANGLA_REASON, 1)
        move_api(recruiter_csrf, application.id, "hired", version=2)
        move_api(recruiter_csrf, application.id, "nowhere", version=2)
        move_api(recruiter_csrf, application.id, "screening", version=2, csrf=False)
        move_api(recruiter_csrf, 999999, "screening", version=1)

    lines = log_lines(caplog, "applications.pipeline")
    assert [line["result"] for line in lines] == [
        "moved",
        "stale",
        "conflict",
        "invalid",
        "csrf_failed",
        "not_found",
    ]
    assert {line["message"] for line in lines} == {"application.move"}
    assert (lines[0]["from_step"], lines[0]["to_step"]) == ("screening", "applied")
    assert lines[0]["recruiter_id"] == recruiter.id
    assert "to_step" not in lines[3]
    text = json.dumps(lines, ensure_ascii=False)
    for private in ("নুসরাত জাহান", NUSRAT, BANGLA_REASON, "nowhere"):
        assert private not in text


def test_nfr6_9_cv_download_log_lines_carry_ids_and_result_but_no_personal_data(
    recruiter_client, recruiter, open_job, cv_dir, caplog
):
    application = ApplyService.apply(
        open_job.id, "Nusrat Jahan", NUSRAT, upload("nusrat-private-cv.pdf"), FROZEN_NOW
    )

    with caplog.at_level(logging.INFO, logger="applications.cv"):
        recruiter_client.get(f"/api/v1/applications/{application.id}/cv")
        (cv_dir / application.cv_file).unlink()
        recruiter_client.get(f"/api/v1/applications/{application.id}/cv")

    lines = log_lines(caplog, "applications.cv")
    assert [(line["message"], line["result"]) for line in lines] == [
        ("application.cv_download", "sent"),
        ("application.cv_download", "missing"),
    ]
    assert {line["application_id"] for line in lines} == {application.id}
    assert {line["recruiter_id"] for line in lines} == {recruiter.id}
    text = json.dumps(lines)
    for private in ("Nusrat Jahan", NUSRAT, "nusrat-private-cv.pdf", application.cv_file):
        assert private not in text


def _list_queries(client) -> int:
    with CaptureQueriesContext(connection) as queries:
        assert client.get("/api/v1/applications").status_code == 200
    return len(queries)


def test_nfr9_5_the_list_uses_the_same_number_of_queries_for_1_and_20_rows(
    recruiter_client, open_job
):
    make_application(open_job)
    one_row = _list_queries(recruiter_client)
    for _ in range(19):
        make_application(open_job, "screening")

    assert _list_queries(recruiter_client) == one_row


def test_br5_3_hired_count_counts_the_hired_applicants_and_the_job_closes_when_full(
    csrf_client, open_job
):
    from applications.selectors import hired_count
    from jobs.selectors import public_jobs, staff_jobs

    assert open_job.openings == 2
    make_application(open_job, "hired")
    make_application(open_job, "offer")
    assert hired_count(open_job.id) == 1
    assert staff_jobs().get(pk=open_job.pk).hired == 1
    assert public_jobs(FROZEN_NOW).filter(pk=open_job.pk).exists()

    make_application(open_job, "hired")

    assert hired_count(open_job.id) == 2
    assert staff_jobs().get(pk=open_job.pk).hired == 2
    assert not public_jobs(FROZEN_NOW).filter(pk=open_job.pk).exists()
    assert_error(apply_api(csrf_client, open_job.id), 409, "conflict")


def test_br5_3_a_job_with_no_hires_counts_0_in_the_subquery_and_stays_listed(open_job):
    from jobs.selectors import public_jobs, staff_jobs

    assert staff_jobs().get(pk=open_job.pk).hired == 0
    assert list(public_jobs(FROZEN_NOW)) == [open_job]


def test_br5_3_hired_count_agrees_with_the_subquery_for_every_job(open_job, frozen_now):
    from applications.selectors import hired_count
    from jobs.selectors import staff_jobs
    from jobs.tests.factories import make_published_job

    other = make_published_job(frozen_now, title="QA Engineer", openings=5)
    for job, steps in ((open_job, ["hired", "applied"]), (other, ["hired", "hired", "rejected"])):
        for step in steps:
            make_application(job, step, rejected_from="applied" if step == "rejected" else "")

    assert {job.id: job.hired for job in staff_jobs()} == {
        job.id: hired_count(job.id) for job in (open_job, other)
    }


def test_nfr5_23_markup_in_a_name_is_shown_as_text_on_the_page(recruiter_client, open_job):
    make_application(open_job, full_name="<script>alert('x')</script>")

    html = recruiter_client.get("/recruiter/applicants").content.decode()

    assert "<script>alert" not in html
    assert "&lt;script&gt;alert" in html


def test_nfr5_23_markup_in_a_reason_comes_back_as_plain_text_and_the_screen_never_uses_html(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "screening")
    markup = "<img src=x onerror=alert(1)>"

    move_api(recruiter_csrf, application.id, "applied", markup, 1)

    [entry] = recruiter_csrf.get(f"/api/v1/applications/{application.id}/history").json()["results"]
    assert entry["reason"] == markup
    template = Path(settings.BASE_DIR, "templates/recruiter/applicants.html").read_text()
    script = Path(settings.BASE_DIR, "static/js/applicants-panel.js").read_text()
    assert "x-html" not in template
    assert "|safe" not in template
    assert "innerHTML" not in script


def test_a_move_refused_by_a_gate_is_a_conflict_the_caller_can_read(recruiter, open_job):
    application = make_application(open_job, "interview")

    with pytest.raises(Conflict) as refused:
        _move(application, recruiter, "offer")

    assert refused.value.extra["current_step"] == "interview"
    assert refused.value.reason == "gate"
