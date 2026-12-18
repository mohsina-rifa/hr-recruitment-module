"""US4.7 Read a pipeline history that cannot be changed."""

from datetime import UTC, datetime

import pytest

from applications.tests.support import history_api, make_application, move_api
from core.tests.support import FROZEN_NOW, assert_error


def _three_moves(client, application):
    move_api(client, application.id, "screening", version=1)
    move_api(client, application.id, "applied", "Moved too early.", 2)
    move_api(client, application.id, "rejected", "Not a match.", 3)


def test_ac4_7_1_three_moves_are_listed_in_order_with_recruiter_time_steps_and_reason(
    recruiter_csrf, recruiter, open_job
):
    application = make_application(open_job)
    _three_moves(recruiter_csrf, application)

    body = history_api(recruiter_csrf, application.id).json()

    assert body["count"] == 3
    steps = [(e["from_step"], e["to_step"], e["reason"]) for e in body["results"]]
    assert steps == [
        ("applied", "screening", ""),
        ("screening", "applied", "Moved too early."),
        ("applied", "rejected", "Not a match."),
    ]
    assert {e["actor"]["name"] for e in body["results"]} == {recruiter.full_name}
    assert set(body["results"][0]) == {
        "id",
        "actor",
        "from_step",
        "to_step",
        "reason",
        "created_at",
    }
    ids = [entry["id"] for entry in body["results"]]
    assert ids == sorted(ids)


def test_ac4_7_2_a_move_time_is_stored_in_utc_and_returned_as_utc(recruiter_csrf, open_job):
    from applications.models import PipelineEvent

    application = make_application(open_job)
    move_api(recruiter_csrf, application.id, "screening", version=1)

    event = PipelineEvent.objects.get()
    assert event.created_at == FROZEN_NOW
    assert event.created_at.utcoffset().total_seconds() == 0
    [entry] = history_api(recruiter_csrf, application.id).json()["results"]
    assert entry["created_at"] == "2026-06-14T04:00:00Z"


def test_ac4_7_2_the_page_shows_times_in_dhaka(recruiter_client, open_job):
    # 20:00 UTC on 14 June is 02:00 on 15 June in Dhaka.
    make_application(open_job, created_at=datetime(2026, 6, 14, 20, 0, tzinfo=UTC))

    html = recruiter_client.get("/recruiter/applicants").content.decode()

    assert "15 Jun 2026" in html
    assert "14 Jun 2026" not in html


@pytest.mark.parametrize("method", ["put", "patch", "delete", "post"])
def test_ac4_7_3_no_endpoint_updates_or_deletes_a_history_entry(recruiter_csrf, open_job, method):
    application = make_application(open_job)
    move_api(recruiter_csrf, application.id, "screening", version=1)
    token = {"HTTP_X_CSRFTOKEN": recruiter_csrf.cookies["csrftoken"].value}

    for path in (
        f"/api/v1/applications/{application.id}/history",
        f"/api/v1/applications/{application.id}",
    ):
        response = getattr(recruiter_csrf, method)(path, {}, format="json", **token)
        assert_error(response, 405, "method_not_allowed")
    assert history_api(recruiter_csrf, application.id).json()["count"] == 1


def test_ac4_7_4_the_model_refuses_to_edit_or_delete_a_saved_history_entry(recruiter, open_job):
    from applications.models import PipelineEvent
    from audit.models import AppendOnlyError

    application = make_application(open_job)
    event = PipelineEvent.objects.create(
        application=application,
        actor=recruiter,
        from_step="applied",
        to_step="screening",
        created_at=FROZEN_NOW,
    )

    event.reason = "Changed later."
    with pytest.raises(AppendOnlyError):
        event.save()
    with pytest.raises(AppendOnlyError):
        event.delete()
    with pytest.raises(AppendOnlyError):
        PipelineEvent.objects.filter(pk=event.pk).update(reason="Changed later.")
    with pytest.raises(AppendOnlyError):
        PipelineEvent.objects.filter(pk=event.pk).delete()
    assert PipelineEvent.objects.get().reason == ""


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE applications_pipelineevent SET reason = 'Changed later.' WHERE id = %s",
        "DELETE FROM applications_pipelineevent WHERE id = %s",
    ],
    ids=["update", "delete"],
)
def test_ac4_7_4_the_database_refuses_raw_sql_that_edits_or_deletes_a_history_entry(
    recruiter, open_job, statement
):
    from django.db import DatabaseError, connection, transaction

    from applications.models import PipelineEvent

    event = PipelineEvent.objects.create(
        application=make_application(open_job),
        actor=recruiter,
        from_step="applied",
        to_step="screening",
        created_at=FROZEN_NOW,
    )

    with (
        pytest.raises(DatabaseError, match="Pipeline history is append-only"),
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(statement, [event.pk])
    assert PipelineEvent.objects.get().reason == ""


def test_ac4_7_4_the_database_still_accepts_new_history_entries_in_bulk(recruiter, open_job):
    from applications.models import PipelineEvent

    application = make_application(open_job)
    PipelineEvent.objects.bulk_create(
        [
            PipelineEvent(
                application=application,
                actor=recruiter,
                from_step="applied",
                to_step="screening",
                created_at=FROZEN_NOW,
            ),
            PipelineEvent(
                application=application,
                actor=recruiter,
                from_step="screening",
                to_step="interview",
                created_at=FROZEN_NOW,
            ),
        ]
    )

    assert PipelineEvent.objects.count() == 2


def test_ac4_7_4_deleting_the_application_or_the_recruiter_cannot_remove_the_history(
    recruiter, open_job
):
    from django.db.models import ProtectedError

    from applications.models import PipelineEvent

    application = make_application(open_job)
    PipelineEvent.objects.create(
        application=application,
        actor=recruiter,
        from_step="applied",
        to_step="screening",
        created_at=FROZEN_NOW,
    )

    with pytest.raises(ProtectedError):
        application.delete()
    with pytest.raises(ProtectedError):
        recruiter.delete()


def test_ac4_7_4_edge_a_move_to_the_same_step_cannot_be_stored(recruiter, open_job):
    from django.db import IntegrityError, transaction

    from applications.models import PipelineEvent

    application = make_application(open_job)

    with pytest.raises(IntegrityError), transaction.atomic():
        PipelineEvent.objects.create(
            application=application,
            actor=recruiter,
            from_step="applied",
            to_step="applied",
            created_at=FROZEN_NOW,
        )


def test_ac4_7_5_an_interviewer_requesting_the_history_answers_403(interviewer_client, open_job):
    application = make_application(open_job)

    assert_error(history_api(interviewer_client, application.id), 403, "forbidden")


def _many_events(application, actor, count):
    from applications.models import PipelineEvent

    steps = ("applied", "screening")
    PipelineEvent.objects.bulk_create(
        PipelineEvent(
            application=application,
            actor=actor,
            from_step=steps[number % 2],
            to_step=steps[(number + 1) % 2],
            created_at=FROZEN_NOW,
        )
        for number in range(count)
    )


def test_ac4_7_6_a_long_history_is_paged_with_at_most_100_entries_per_page(
    recruiter_client, recruiter, open_job
):
    application = make_application(open_job)
    _many_events(application, recruiter, 101)

    default = history_api(recruiter_client, application.id).json()
    first = history_api(recruiter_client, application.id, page_size=100).json()
    second = history_api(recruiter_client, application.id, page_size=100, page=2).json()

    assert (default["count"], len(default["results"])) == (101, 20)
    assert (len(first["results"]), len(second["results"])) == (100, 1)
    assert second["results"][0]["id"] > first["results"][-1]["id"]


def test_ac4_7_6_a_history_page_size_of_101_answers_422_naming_page_size(
    recruiter_client, open_job
):
    application = make_application(open_job)

    assert_error(
        history_api(recruiter_client, application.id, page_size=101),
        422,
        "validation_error",
        "page_size",
    )


def test_ac4_7_7_an_applicant_with_no_moves_has_an_empty_history(recruiter_client, open_job):
    application = make_application(open_job)

    body = history_api(recruiter_client, application.id).json()

    assert (body["count"], body["results"]) == (0, [])
    page = recruiter_client.get("/recruiter/applicants").content.decode()
    assert "No moves have been made yet." in page
