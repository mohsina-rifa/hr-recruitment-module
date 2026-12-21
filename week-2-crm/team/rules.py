"""Team rows on plain values: no database, no network (BR5.3, BR5.5, BR5.6).

The service reads the counts from the database; this module only joins them to the
salesperson list in id order, with zero for a salesperson who has no matching rows.
"""


def team_rows(salespeople: list[tuple[int, str]], counts: dict[int, dict]) -> list[dict]:
    """One row per salesperson, in the order given. `counts` maps owner id to overdue and done."""
    rows = []
    for user_id, name in salespeople:
        found = counts.get(user_id, {})
        rows.append(
            {
                "user_id": user_id,
                "name": name,
                "overdue": int(found.get("overdue", 0)),
                "done_this_week": int(found.get("done", 0)),
            }
        )
    return rows
