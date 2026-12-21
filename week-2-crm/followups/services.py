"""Follow-up lifecycle: plan, Done, cancel, reschedule (BR3.1 to BR3.10, BR3.15).

Every write runs in one transaction with its history event. The order is fixed (SRS 3.9):
lock the lead row, then the owner's PLANNED rows by ascending id, then re-read the follow-up
under that lock. Authorization (401, 403, 404) happens in the views before this module runs.
"""

from datetime import UTC, date, datetime, time

from django.db import IntegrityError, transaction

from crm.api_errors import Conflict, NotFound, ValidationFailed
from domain_shared.locks import lock_lead, lock_planned
from domain_shared.time_core import dhaka_now, dhaka_to_utc_minute, dhaka_wall_clock
from followups import rules
from followups.models import FollowUp, FollowUpStatus
from history.models import EventType
from history.services import write_event
from leads.models import Lead

LOCKED_MESSAGE = "This follow-up is Done or Cancelled and can no longer change."
CLASH_MESSAGE = "You already have a planned follow-up at this date and time."
MOVE_CLASH_MESSAGE = "The new owner already has a planned follow-up at the same time."
PAST_MESSAGE = "Choose a time later than the current Dhaka time."


def _conflict_entry(follow_up: FollowUp) -> dict:
    return {"follow_up_id": follow_up.pk, "scheduled_at": follow_up.scheduled_at.isoformat()}


def _check_fields(checks: dict) -> None:
    """Raise one 422 naming every bad field. `checks` maps field name to its error or None."""
    fields = {name: message for name, message in checks.items() if message}
    if fields:
        raise ValidationFailed(fields=fields)


def _schedule_fields(data: dict) -> dict:
    return {
        "scheduled_date": rules.date_error(data.get("scheduled_date")),
        "start_time": rules.time_error(data.get("start_time")),
    }


def _scheduled_utc(data: dict) -> datetime:
    """Convert the checked Dhaka date and start time to the UTC whole minute."""
    return dhaka_to_utc_minute(
        date.fromisoformat(data["scheduled_date"]), time.fromisoformat(data["start_time"])
    )


def _check_future(scheduled_utc: datetime) -> None:
    if rules.is_past_minute(scheduled_utc, dhaka_now()):
        raise ValidationFailed(fields={"scheduled_at": PAST_MESSAGE})


def _find_clash(owner_id: int, scheduled_utc: datetime, exclude_id=None):
    """The owner's PLANNED follow-up at this minute, if any (BR3.4). Call under the lock."""
    rows = FollowUp.objects.filter(
        owner_id=owner_id, status=FollowUpStatus.PLANNED, scheduled_at=scheduled_utc
    )
    if exclude_id is not None:
        rows = rows.exclude(pk=exclude_id)
    return rows.first()


def _lock_lead_or_404(lead_id: int) -> None:
    try:
        lock_lead(lead_id)
    except Lead.DoesNotExist as exc:
        raise NotFound() from exc


def _lock_and_read(follow_up_id: int, actor_id: int) -> FollowUp:
    """Lock the lead, then the owner's PLANNED rows, then re-read the follow-up under the lock."""
    # The unlocked read of lead_id is safe: the follow_up guard trigger (BR5.12, migration 0002)
    # refuses any change to lead_id on every row, so the lead that is locked below is the lead
    # this row belongs to, whatever happens while this request waits for the lock (BR5.13).
    current = FollowUp.objects.filter(pk=follow_up_id).first()
    if current is None:
        raise NotFound()
    _lock_lead_or_404(current.lead_id)
    lock_planned([current.owner_id])
    follow_up = FollowUp.objects.select_for_update().get(pk=follow_up_id)
    # The owner may have changed while this request waited (a reassignment): re-check (BR3.14).
    if follow_up.owner_id != actor_id:
        raise NotFound()
    return follow_up


def plan_follow_up(actor, lead_id: int, data: dict) -> FollowUp:
    _check_fields(
        {
            "kind": rules.kind_error(data.get("kind")),
            "note": rules.note_error(data.get("note")),
            **_schedule_fields(data),
        }
    )
    scheduled_utc = _scheduled_utc(data)

    with transaction.atomic():
        _lock_lead_or_404(lead_id)
        lock_planned([actor.pk])
        _check_future(scheduled_utc)
        clash = _find_clash(actor.pk, scheduled_utc)
        if clash is not None:
            raise Conflict(CLASH_MESSAGE, conflicts=[_conflict_entry(clash)])
        try:
            with transaction.atomic():
                follow_up = FollowUp.objects.create(
                    lead_id=lead_id,
                    owner_id=actor.pk,
                    kind=data["kind"],
                    status=FollowUpStatus.PLANNED,
                    scheduled_at=scheduled_utc,
                    note=data["note"],
                )
        except IntegrityError as exc:
            # The partial unique index is the last guard; the lock above normally catches it first.
            raise Conflict(CLASH_MESSAGE) from exc
        write_event(
            lead_id,
            actor.pk,
            EventType.PLANNED,
            {
                "follow_up_id": follow_up.pk,
                "kind": follow_up.kind,
                "scheduled_at": dhaka_wall_clock(scheduled_utc),
            },
        )
    return follow_up


def _close(actor, follow_up_id: int, status: str, field: str, value, check) -> FollowUp:
    """Shared path for Done and cancel: the same lock, status and history rules (BR3.7, BR3.8)."""
    with transaction.atomic():
        current = _lock_and_read(follow_up_id, actor.pk)
        if current.status != FollowUpStatus.PLANNED:
            raise Conflict(LOCKED_MESSAGE)
        _check_fields({field: check(value)})
        current.status = status
        setattr(current, field, value)
        current.completed_at = datetime.now(UTC)
        current.save(update_fields=["status", field, "completed_at"])
        event = EventType.DONE if status == FollowUpStatus.DONE else EventType.CANCELLED
        write_event(current.lead_id, actor.pk, event, {"follow_up_id": current.pk, field: value})
    return current


def mark_done(actor, follow_up_id: int, outcome) -> FollowUp:
    return _close(actor, follow_up_id, FollowUpStatus.DONE, "outcome", outcome, rules.outcome_error)


def cancel_follow_up(actor, follow_up_id: int, reason) -> FollowUp:
    return _close(
        actor, follow_up_id, FollowUpStatus.CANCELLED, "reason", reason, rules.reason_error
    )


def reschedule_follow_up(actor, follow_up_id: int, data: dict) -> FollowUp:
    with transaction.atomic():
        current = _lock_and_read(follow_up_id, actor.pk)
        if current.status != FollowUpStatus.PLANNED:
            raise Conflict(LOCKED_MESSAGE)
        _check_fields(_schedule_fields(data))
        new_utc = _scheduled_utc(data)
        _check_future(new_utc)
        clash = _find_clash(current.owner_id, new_utc, exclude_id=current.pk)
        if clash is not None:
            raise Conflict(CLASH_MESSAGE, conflicts=[_conflict_entry(clash)])
        old_text = dhaka_wall_clock(current.scheduled_at)
        current.scheduled_at = new_utc
        try:
            with transaction.atomic():
                current.save(update_fields=["scheduled_at"])
        except IntegrityError as exc:
            raise Conflict(CLASH_MESSAGE) from exc
        write_event(
            current.lead_id,
            actor.pk,
            EventType.RESCHEDULED,
            {"follow_up_id": current.pk, "from": old_text, "to": dhaka_wall_clock(new_utc)},
        )
    return current


def move_planned(lead_id: int, from_owner_id: int, to_owner_id: int) -> list[FollowUp]:
    """Move the lead's PLANNED follow-ups to the receiving owner (C7; BR3.12, BR3.13).

    Runs inside the reassignment transaction, after lock_lead. It locks both owners' PLANNED
    rows in ascending id order. If any moving row lands on a PLANNED row of the receiving owner,
    it raises 409 listing every clash and moves nothing. Done and Cancelled rows are untouched.
    """
    rows = lock_planned([from_owner_id, to_owner_id])
    moving = [row for row in rows if row.lead_id == lead_id and row.owner_id == from_owner_id]
    receiving = [row for row in rows if row.owner_id == to_owner_id]

    conflicts = _move_clashes(moving, receiving, to_owner_id)
    if conflicts:
        raise Conflict(MOVE_CLASH_MESSAGE, conflicts=conflicts)

    try:
        # A savepoint keeps the outer transaction usable if the index refuses a move (AC3.8.4).
        with transaction.atomic():
            for mover in moving:
                mover.owner_id = to_owner_id
                mover.save(update_fields=["owner"])
    except IntegrityError as exc:
        # A concurrent reassignment took the slot first; the index is the last guard (R3.2).
        # Re-read the receiving rows so the 409 still names every clash.
        receiving = FollowUp.objects.filter(owner_id=to_owner_id, status=FollowUpStatus.PLANNED)
        conflicts = _move_clashes(moving, receiving, to_owner_id)
        raise Conflict(MOVE_CLASH_MESSAGE, conflicts=conflicts) from exc
    return moving


def _move_clashes(moving, receiving, to_owner_id: int) -> list[dict]:
    """Every moving row that lands on a receiving row at the same minute (BR3.12)."""
    return [
        {
            "follow_up_id": existing.pk,
            "moving_follow_up_id": mover.pk,
            "scheduled_at": existing.scheduled_at.isoformat(),
            "owner_id": to_owner_id,
        }
        for mover in moving
        for existing in receiving
        if existing.scheduled_at == mover.scheduled_at
    ]
