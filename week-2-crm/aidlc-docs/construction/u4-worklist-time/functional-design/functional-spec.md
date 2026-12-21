# Functional Specification: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `stories.md` (US4.1 to US4.4), `rules.md` (BR4.1 to BR4.12), `entities.md`, `functional-design-questions.md`, U3 `functional-spec.md`.

## 1. Scope

The worklist for a salesperson: Overdue, Today and Upcoming follow-ups grouped by the Dhaka calendar day, in a stable order, paged by 50, with Done, Cancel and Reschedule on each row. The Dhaka display rule for every time on the screen.

## 2. Endpoint

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `/api/worklist` | salesperson (own only) | Overdue, Today and Upcoming lists; query `page` |
| GET | `/worklist/` | salesperson | The worklist screen |

Actions reuse the U3 routes: `POST /api/follow-ups/<id>/done`, `POST /api/follow-ups/<id>/cancel`, `POST /api/follow-ups/<id>/reschedule`.

## 3. Response shape

```json
{
  "dhaka_today": "2026-12-20",
  "overdue": { "results": [FollowUp], "page": 1, "page_size": 50 },
  "today": { "results": [FollowUp], "page": 1, "page_size": 50 },
  "upcoming": { "results": [FollowUp], "page": 1, "page_size": 50 }
}
```

Each `FollowUp` is the U3 follow-up response with `scheduled_at` shown in Dhaka time (`scheduled_dhaka`) and the lead name. Empty groups return an empty `results` list and the screen shows the plain text message (BR4.12).

## 4. Flow

1. The salesperson opens the worklist.
2. The server takes the current Dhaka date (BR4.3), filters to the caller's PLANNED follow-ups (BR4.1), groups them by Dhaka day (BR4.2), sorts each group (BR4.5) and returns the page asked for in each group (BR4.6).
3. Each row offers Done, Cancel and Reschedule. Each action calls the U3 service (BR4.8); a reschedule keeps the future-time rule (BR4.9).
4. Refresh re-reads the Dhaka date (BR4.3).

## 5. Error corners

| Case | Response |
|---|---|
| No sign-in | 401 |
| Manager calls the worklist | 403 (BR4.7) |
| `page` below 1, or not a number | 422 naming `page` |
| `page` past the last | 200 with an empty `results` list |
| Reschedule to a past time | 422 naming `scheduled_at` (U3 rule) |
| Done or Cancel on a terminal row | 409 (U3 rule) |

## 6. Screen

- Three sections in order: Overdue, Today, Upcoming. Each has a heading and a count.
- Each row shows the lead name, the kind, the time in Dhaka time with the label "Dhaka time", and its actions.
- Empty section: the plain text message (BR4.12).
- Single column at 375 px; keyboard order follows the rows; no script-only control.

## 7. Time display

Every time shown on the screen is converted to Dhaka time and labelled (BR4.10). The shared display helper from `domain_shared/time_core.py` is extended in U4 for the label; the history read reuses it in U5.

## 8. Out of scope

- Team and manager views (U5). The history read (U5).
