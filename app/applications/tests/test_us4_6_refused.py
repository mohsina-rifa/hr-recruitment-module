"""US4.6 Refused moves explain what is allowed: every allowed and every forbidden move from
every step, bad input, the temporary Offer and Hired checks, and who may move at all.

AC4.6.4 (the message beside the control in the screen) is tested in the browser tests.
AC4.6.5 is completed in u5-interviews and AC4.6.6 in u6-offers; until then Interview ->
Offer and Offer -> Hired are always refused with the explaining message, tested here.
"""

import pytest

from applications.tests.support import (
    STEPS,
    assert_moved,
    assert_refused,
    event_count,
    make_application,
    move_api,
    reloaded,
)
from core.tests.support import assert_error

# BR1.1 written out independently of the code: (step, rejected_from) -> allowed targets,
# each with whether it needs a reason, in the order the API lists them.
MOVE_TABLE = {
    ("applied", ""): {"screening": False, "rejected": False, "withdrawn": True},
    ("screening", ""): {"interview": False, "applied": True, "rejected": False, "withdrawn": True},
    ("interview", ""): {"offer": False, "screening": True, "rejected": False, "withdrawn": True},
    ("offer", ""): {"hired": False, "interview": True, "rejected": False, "withdrawn": True},
    ("rejected", "applied"): {"applied": True},
    ("rejected", "screening"): {"screening": True},
    ("rejected", "interview"): {"interview": True},
    ("rejected", "offer"): {"offer": True},
    ("hired", ""): {},
    ("withdrawn", ""): {},
}
GATED = {("interview", "offer"): "completed interview", ("offer", "hired"): "accepted offer"}
FORBIDDEN = [
    (step, rejected_from, target)
    for (step, rejected_from), allowed in MOVE_TABLE.items()
    for target in STEPS
    if target not in allowed
]
ALLOWED = [
    (step, rejected_from, target)
    for (step, rejected_from), allowed in MOVE_TABLE.items()
    for target in allowed
    if (step, target) not in GATED
]


def _state_id(case):
    step, rejected_from, target = case
    return f"{step}{'(' + rejected_from + ')' if rejected_from else ''}->{target}"


@pytest.mark.parametrize("case", FORBIDDEN, ids=map(_state_id, FORBIDDEN))
def test_ac4_6_1_every_move_outside_the_allowed_list_answers_409_with_step_and_allowed_moves(
    recruiter_csrf, open_job, case
):
    step, rejected_from, target = case
    application = make_application(open_job, step, rejected_from=rejected_from)

    response = move_api(recruiter_csrf, application.id, target, "A reason.", 1)

    assert assert_refused(response, step) == list(MOVE_TABLE[(step, rejected_from)])
    expected = [
        {"to_step": to_step, "reason_required": needed}
        for to_step, needed in MOVE_TABLE[(step, rejected_from)].items()
    ]
    listed = response.json()["allowed_moves"]
    assert [{key: move[key] for key in ("to_step", "reason_required")} for move in listed] == (
        expected
    )
    assert (reloaded(application).step, event_count(application)) == (step, 0)


@pytest.mark.parametrize("case", ALLOWED, ids=map(_state_id, ALLOWED))
def test_every_allowed_move_from_every_step_succeeds_and_sets_rejected_from(
    recruiter_csrf, open_job, case
):
    step, rejected_from, target = case
    application = make_application(open_job, step, rejected_from=rejected_from)

    body = assert_moved(move_api(recruiter_csrf, application.id, target, "A reason.", 1), target, 2)

    assert body["rejected_from"] == (step if target == "rejected" else "")
    assert event_count(application) == 1


@pytest.mark.parametrize(("step", "target"), list(GATED))
def test_interview_to_offer_and_offer_to_hired_answer_409_explaining_what_is_needed_until_u5_u6(
    recruiter_csrf, open_job, step, target
):
    application = make_application(open_job, step)

    response = move_api(recruiter_csrf, application.id, target, version=1)

    assert target in assert_refused(response, step)
    assert GATED[(step, target)] in response.json()["message"]
    assert (reloaded(application).step, event_count(application)) == (step, 0)


@pytest.mark.parametrize("to_step", ["archived", "Screening", "", 3])
def test_ac4_6_2_an_unknown_target_step_answers_422_naming_to_step(
    recruiter_csrf, open_job, to_step
):
    application = make_application(open_job)

    response = move_api(recruiter_csrf, application.id, to_step, version=1)

    assert_error(response, 422, "validation_error", "to_step")
    assert reloaded(application).step == "applied"


@pytest.mark.parametrize("version", [None, 0, -1, "abc", 1.5, True])
def test_a_missing_or_malformed_version_answers_422_naming_version(
    recruiter_csrf, open_job, version
):
    application = make_application(open_job)
    sent = {} if version is None else {"version": version}

    response = move_api(recruiter_csrf, application.id, "screening", **sent)

    assert_error(response, 422, "validation_error", "version")


def test_every_bad_move_field_is_named_in_one_answer_and_the_value_is_not_echoed(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    response = move_api(recruiter_csrf, application.id, "<b>nowhere</b>", "ক" * 501, "x")

    body = assert_error(response, 422, "validation_error")
    assert {"to_step", "reason", "version"} <= set(body["fields"])
    assert "nowhere" not in response.content.decode()


def test_a_move_body_that_is_not_an_object_answers_422(recruiter_csrf, open_job):
    application = make_application(open_job)
    token = recruiter_csrf.cookies["csrftoken"].value

    response = recruiter_csrf.post(
        f"/api/v1/applications/{application.id}/moves",
        ["screening"],
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )

    assert_error(response, 422, "validation_error", "to_step")


def test_ac4_6_3_after_a_refused_move_nothing_about_the_applicant_changed_and_no_history(
    recruiter_csrf, open_job
):
    application = make_application(open_job, "screening")
    before = recruiter_csrf.get(f"/api/v1/applications/{application.id}").json()

    move_api(recruiter_csrf, application.id, "offer", version=1)
    move_api(recruiter_csrf, application.id, "applied", version=1)

    assert recruiter_csrf.get(f"/api/v1/applications/{application.id}").json() == before
    assert (
        recruiter_csrf.get(f"/api/v1/applications/{application.id}/history").json()["results"] == []
    )


def test_a_move_of_an_unknown_applicant_answers_404(recruiter_csrf, db):
    assert_error(move_api(recruiter_csrf, 999999, "screening", version=1), 404, "not_found")


def test_a_move_without_a_csrf_token_answers_403_csrf_failed_and_changes_nothing(
    recruiter_csrf, open_job
):
    application = make_application(open_job)

    response = move_api(recruiter_csrf, application.id, "screening", version=1, csrf=False)

    assert_error(response, 403, "csrf_failed")
    assert (reloaded(application).step, event_count(application)) == ("applied", 0)


def test_an_interviewer_moving_an_applicant_answers_403_forbidden_even_without_a_token(
    interviewer_csrf, open_job
):
    application = make_application(open_job)

    assert_error(
        move_api(interviewer_csrf, application.id, "screening", version=1), 403, "forbidden"
    )
    assert_error(
        move_api(interviewer_csrf, application.id, "screening", version=1, csrf=False),
        403,
        "forbidden",
    )
    assert reloaded(application).step == "applied"


def test_a_signed_out_visitor_moving_an_applicant_answers_401(api_client, open_job):
    application = make_application(open_job)

    response = api_client.post(
        f"/api/v1/applications/{application.id}/moves",
        {"to_step": "screening", "version": 1},
        format="json",
    )

    assert_error(response, 401, "not_authenticated")
    assert reloaded(application).step == "applied"


# Access on every U4 address (NFR5.20).

READS = ["", "/history", "/cv"]


@pytest.mark.parametrize("suffix", READS)
def test_every_applicant_address_answers_401_when_signed_out(api_client, open_job, suffix):
    application = make_application(open_job)

    assert_error(
        api_client.get(f"/api/v1/applications/{application.id}{suffix}"), 401, "not_authenticated"
    )
    assert_error(api_client.get("/api/v1/applications"), 401, "not_authenticated")


@pytest.mark.parametrize("suffix", READS)
def test_every_applicant_address_answers_403_for_an_interviewer(
    interviewer_client, open_job, suffix
):
    application = make_application(open_job)

    assert_error(
        interviewer_client.get(f"/api/v1/applications/{application.id}{suffix}"), 403, "forbidden"
    )
    assert_error(interviewer_client.get("/api/v1/applications"), 403, "forbidden")


@pytest.mark.parametrize("suffix", READS)
def test_every_applicant_address_answers_404_for_an_unknown_applicant(recruiter_client, suffix):
    assert_error(recruiter_client.get(f"/api/v1/applications/999999{suffix}"), 404, "not_found")


def test_reading_one_applicant_answers_200_with_the_row(recruiter_client, open_job):
    application = make_application(open_job, "rejected", rejected_from="applied")

    body = recruiter_client.get(f"/api/v1/applications/{application.id}").json()

    assert body["id"] == application.id
    assert (body["step"], body["rejected_from"], body["version"]) == ("rejected", "applied", 1)
    assert body["allowed_moves"] == [
        {"to_step": "applied", "kind": "undo_reject", "reason_required": True}
    ]
