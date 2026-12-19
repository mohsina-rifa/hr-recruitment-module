"""Lock helper signatures (contract C9, SRS 3.9 lock order).

U1 gives these names and signatures only. U2 (lead rows) and U3 (Planned follow-up rows)
implement the bodies and apply the lock order: the lead row first, then the Planned rows
by ascending id. Until they do, calling a helper fails loudly rather than silently not locking.
"""


def lock_lead(lead_id: int) -> None:
    raise NotImplementedError("lock_lead is implemented in U2 (Leads).")


def lock_planned(owner_id: int, scheduled_date) -> None:
    raise NotImplementedError("lock_planned is implemented in U3 (FollowUps).")
