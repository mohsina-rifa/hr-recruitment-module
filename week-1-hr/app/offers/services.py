"""Write-side operations owned by the Offers area (contract C8).

Order for every direct offer write (u6 functional-spec W1-W5): the 404 check, then the field
checks, with no lock; then the settle step; then, inside `locked()`, the job row lock, then the
application row lock, then the offer row lock (C9 lock order, the same order the pipeline and
the jobs area use, so no two writes wait on each other); then the status, step and opening
checks; then the write and its audit entry, in one transaction.

The settle step stores a Sent offer past its cutoff as Expired in its own committed transaction
(BR5.4, NFR12.20), so a later refusal never rolls the expiry back and an expired offer never
blocks a new one. Reads never settle.
"""

import logging
from datetime import datetime

from django.db import transaction

from applications import selectors as application_selectors
from applications.rules import OFFER
from audit import services as audit
from core.errors import Conflict, NotFound, TryAgain, to_problem
from core.locking import locked
from jobs import selectors as job_selectors
from offers import rules, selectors
from offers.models import EXPIRED, SENT, WITHDRAWN, Offer, OfferClause
from offers.serializers import (
    OfferChangeSerializer,
    OfferCreateSerializer,
    OfferResponseSerializer,
    OfferWithdrawSerializer,
)

logger = logging.getLogger("offers.service")

CREATE_EVENT = "offer.create"
UPDATE_EVENT = "offer.update"
SEND_EVENT = "offer.send"
RESPOND_EVENT = "offer.respond"
WITHDRAW_EVENT = "offer.withdraw"
EXPIRE_EVENT = "offer.expire"
CREATED_ACTION = "offer.created"
UPDATED_ACTION = "offer.updated"
SENT_ACTION = "offer.sent"
RESPONDED_ACTION = "offer.responded"
EXPIRED_ACTION = "offer.expired"
WITHDRAWN_ACTION = "offer.withdrawn"


def log_event(event: str, result: str, ids: dict) -> None:
    """One log line per call: ids and the result only, never a name, salary or reason (NFR6.13)."""
    extra = {key: ids.get(key) for key in ("offer_id", "application_id", "actor_id")}
    logger.info(event, extra={**extra, "result": result})


def result_of(exc: Exception) -> str:
    if isinstance(exc, TryAgain):
        return "try_again"
    if isinstance(exc, NotFound):
        return "not_found"
    problem = to_problem(exc)
    if problem is None:
        return "server_error"
    return "invalid" if problem.code == "validation_error" else problem.code


def _logged(event: str, ids: dict, work) -> Offer:
    """Run `work()` and log its outcome; `work` fills in the ids it learns along the way."""
    try:
        offer = work()
    except Exception as exc:
        log_event(event, result_of(exc), ids)
        raise
    log_event(event, "ok", ids)
    return offer


def _valid(serializer_class, data) -> dict:
    form = serializer_class(data=data)
    form.is_valid(raise_exception=True)
    return form.validated_data


def _date_text(day) -> str | None:
    return day.isoformat() if day is not None else None


def _expire_lapsed(application_id: int, actor, now: datetime) -> None:
    """Store the application's Sent offers past their cutoff as Expired, audited (BR5.4).

    Call with the job and application already locked, so the offer locks come last.
    """
    for offer in selectors.lapsed_for_update(application_id, now):
        offer.status = EXPIRED
        offer.save(update_fields=["status"])
        audit.record(actor, EXPIRED_ACTION, offer, {})
        ids = {"offer_id": offer.id, "application_id": application_id, "actor_id": actor.id}
        transaction.on_commit(lambda ids=ids: log_event(EXPIRE_EVENT, "ok", ids))


def _settle(job_id: int, application_id: int, actor, now: datetime) -> None:
    """The settle step of every direct write, committed on its own (NFR12.20).

    Most writes find nothing to settle, so they take no extra locks; the check is repeated
    under the locks, where it decides.
    """
    if not selectors.has_lapsed_offer(application_id, now):
        return
    with locked():
        job_selectors.lock_job(job_id)
        application_selectors.get_for_update(application_id)
        _expire_lapsed(application_id, actor, now)


def _settle_in_place(application_id: int, actor, now: datetime) -> None:
    """The settle step inside a caller's transaction that already holds the job and
    application locks: the pipeline's move."""
    _expire_lapsed(application_id, actor, now)


def _lock_offer(job_id: int, application_id: int, offer_id: int):
    """Inside `locked()`: the job, then the application, then the offer (C9)."""
    job = job_selectors.lock_job(job_id)
    application = application_selectors.get_for_update(application_id)
    return job, application, selectors.get_for_update(offer_id)


def _locate(offer_id: int, ids: dict) -> tuple[int, int]:
    job_id, application_id = selectors.ids_of(offer_id)
    ids["application_id"] = application_id
    return job_id, application_id


def _copy_clauses(offer: Offer, employment_type: str) -> None:
    """Freeze the letter: the type's clauses copied in order, numbered from 1 (BR1.4, BR1.5)."""
    chosen = rules.clauses_for(selectors.catalogue(), employment_type)
    OfferClause.objects.bulk_create(
        OfferClause(offer=offer, clause=clause, title=clause.title, body=clause.body, position=n)
        for n, clause in enumerate(chosen, start=1)
    )


def _create(application_id: int, actor, now: datetime, data, ids: dict) -> Offer:
    ids["application_id"] = application_id
    job_id = application_selectors.job_id_of(application_id)
    fields = _valid(OfferCreateSerializer, data)
    _settle(job_id, application_id, actor, now)
    with locked():
        job = job_selectors.lock_job(job_id)
        application = application_selectors.get_for_update(application_id)
        if application.step != OFFER:
            raise Conflict(rules.WRONG_STEP_MESSAGE)
        rules.check_salary(fields["salary"], job)
        if selectors.has_open_offer(application_id):
            raise rules.OpenOfferExists()
        differs = bool(rules.snapshot_warnings(application, job))
        # Under a race the `one_open_offer` index fails this INSERT: 409 open_offer_exists.
        offer = Offer.objects.create(
            application=application,
            salary=fields["salary"],
            employment_type=job.employment_type,
            snapshot_differs=differs,
            expires_on=fields.get("expires_on"),
            created_by=actor,
            created_at=now,
        )
        _copy_clauses(offer, job.employment_type)
        details = {
            "employment_type": offer.employment_type,
            "snapshot_differs": differs,
        }
        audit.record(actor, CREATED_ACTION, offer, details)
    ids["offer_id"] = offer.id
    return offer


def _update_expiry(offer_id: int, actor, now: datetime, data, ids: dict) -> Offer:
    job_id, application_id = _locate(offer_id, ids)
    expires_on = _valid(OfferChangeSerializer, data)["expires_on"]
    _settle(job_id, application_id, actor, now)
    with locked():
        _job, _application, offer = _lock_offer(job_id, application_id, offer_id)
        rules.check_expiry_change(offer.status)
        change = {"before": _date_text(offer.expires_on), "after": _date_text(expires_on)}
        offer.expires_on = expires_on
        offer.save(update_fields=["expires_on"])
        audit.record(actor, UPDATED_ACTION, offer, {"expires_on": change})
    return offer


def _send(offer_id: int, actor, now: datetime, ids: dict) -> Offer:
    from jobs.services import committed_openings

    job_id, application_id = _locate(offer_id, ids)
    _settle(job_id, application_id, actor, now)
    with locked():
        job, _application, offer = _lock_offer(job_id, application_id, offer_id)
        rules.check_send(offer.status, offer.expires_on, now)
        # Counted under the job lock, which every send and openings edit takes first (BR3.3).
        rules.check_opening(job.openings, *committed_openings(job_id, now))
        offer.status = SENT
        offer.sent_at = now
        offer.save(update_fields=["status", "sent_at"])
        audit.record(actor, SENT_ACTION, offer, {"expires_on": _date_text(offer.expires_on)})
    return offer


def _respond(offer_id: int, actor, now: datetime, data, ids: dict) -> Offer:
    job_id, application_id = _locate(offer_id, ids)
    response = _valid(OfferResponseSerializer, data)["response"]
    _settle(job_id, application_id, actor, now)
    with locked():
        _job, _application, offer = _lock_offer(job_id, application_id, offer_id)
        rules.check_response(offer.status, response)
        offer.status = response
        offer.responded_at = now
        offer.save(update_fields=["status", "responded_at"])
        audit.record(actor, RESPONDED_ACTION, offer, {"response": response})
    return offer


def _mark_withdrawn(offer: Offer, actor, now: datetime, details: dict) -> None:
    offer.status = WITHDRAWN
    offer.withdrawn_at = now
    offer.save(update_fields=["status", "withdrawn_at"])
    audit.record(actor, WITHDRAWN_ACTION, offer, details)


def _withdraw(offer_id: int, actor, now: datetime, data, ids: dict) -> Offer:
    job_id, application_id = _locate(offer_id, ids)
    reason = _valid(OfferWithdrawSerializer, data)["reason"]
    _settle(job_id, application_id, actor, now)
    with locked():
        _job, _application, offer = _lock_offer(job_id, application_id, offer_id)
        rules.check_withdraw(offer.status)
        _mark_withdrawn(offer, actor, now, {"reason": reason})
    return offer


class OfferService:
    """Each method answers the changed offer or raises the error its answer comes from.

    `now` is passed in by the caller (contract C2). `data` is the request body; the seed
    passes the same shape.
    """

    @staticmethod
    def create(application_id: int, actor, now: datetime, data) -> Offer:
        ids = {"actor_id": actor.id}
        return _logged(CREATE_EVENT, ids, lambda: _create(application_id, actor, now, data, ids))

    @staticmethod
    def update_expiry(offer_id: int, actor, now: datetime, data) -> Offer:
        ids = {"actor_id": actor.id, "offer_id": offer_id}
        return _logged(UPDATE_EVENT, ids, lambda: _update_expiry(offer_id, actor, now, data, ids))

    @staticmethod
    def send(offer_id: int, actor, now: datetime) -> Offer:
        ids = {"actor_id": actor.id, "offer_id": offer_id}
        return _logged(SEND_EVENT, ids, lambda: _send(offer_id, actor, now, ids))

    @staticmethod
    def respond(offer_id: int, actor, now: datetime, data) -> Offer:
        ids = {"actor_id": actor.id, "offer_id": offer_id}
        return _logged(RESPOND_EVENT, ids, lambda: _respond(offer_id, actor, now, data, ids))

    @staticmethod
    def withdraw(offer_id: int, actor, now: datetime, data) -> Offer:
        ids = {"actor_id": actor.id, "offer_id": offer_id}
        return _logged(WITHDRAW_EVENT, ids, lambda: _withdraw(offer_id, actor, now, data, ids))


def withdraw_open_offer(application_id: int, actor, now: datetime) -> bool:
    """Withdraw the application's open offer, if any, and say whether one was withdrawn.

    Called by the pipeline inside its move's transaction on a move to Rejected or Withdrawn and
    on Offer -> Interview, after it has locked the job and the application, so the offer lock
    comes last (C9). A Sent offer past its cutoff is stored Expired, not Withdrawn (BR8.1). Any
    error propagates, so the move rolls back with it (AC6.10.6).
    """
    _settle_in_place(application_id, actor, now)
    offer = selectors.open_for_update(application_id)
    if offer is None:
        return False
    _mark_withdrawn(offer, actor, now, {"by_pipeline": True})
    ids = {"offer_id": offer.id, "application_id": application_id, "actor_id": actor.id}
    # Logged only once the move commits, so a rolled-back move leaves no false "ok" line.
    transaction.on_commit(lambda: log_event(WITHDRAW_EVENT, "ok", ids))
    return True
