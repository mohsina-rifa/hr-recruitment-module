# Functional Specification: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `stories.md` (US5.1 to US5.4, AC4.3.5), `rules.md` (BR5.1 to BR5.14), `functional-design-questions.md`, `entities.md`.

## 1. Scope

The manager's team page (Overdue count and weekly Done count per salesperson), the lead history read for a manager or the lead's owner, and the database rules that keep history append-only. Two corrections from earlier reviews are included (BR5.12, BR5.13).

## 2. Endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `/api/team` | manager | Team list with Overdue and weekly Done counts; query `page` |
| GET | `/team/` | manager | Team page |
| GET | `/api/leads/<id>/history` | manager, or the lead's owner | Lead history; query `page` |
| GET | `/leads/<id>/history/` | manager, or the lead's owner | History screen |
| PUT, PATCH, DELETE | `/api/leads/<id>/history/<event>` | none | 405 (BR5.10) |

## 3. Team response

```json
{
  "dhaka_today": "2026-12-16",
  "week": { "start": "2026-12-13T00:00+06:00", "end": "2026-12-20T00:00+06:00" },
  "page": 1,
  "page_size": 50,
  "results": [
    { "user_id": 3, "name": "Rahim", "overdue": 2, "done_this_week": 5 }
  ]
}
```

## 4. History response

Each entry: `id`, `event_type`, `actor_name`, `occurred_dhaka` (with the "Dhaka time" label), and `facts` (the fields listed in BR5.9). Results are ordered by occurred time then id; 50 per page.

## 5. Flow: team page

1. The manager opens the team page or calls `/api/team`.
2. The server takes the current Dhaka date and the week window (BR5.4).
3. For each salesperson on the page (BR5.2), it counts Overdue PLANNED rows (BR5.3) and DONE rows completed in the window (BR5.5). Counts are computed now (BR5.6).

## 6. Flow: history

1. The caller opens a lead's history.
2. The check order is 401, then 404 for a salesperson who does not own the lead (BR5.7), then the `page` check, then the query.
3. Entries are shown in order, each with the actor, the Dhaka time and its facts (BR5.8, BR5.9).

## 7. Flow: append-only

- The application has no route that changes a history entry (BR5.10). The database refuses UPDATE, DELETE and TRUNCATE on lead_event (BR5.11).
- Every action writes its one event in the same transaction as the action (BR5.14).

## 8. Error corners

| Case | Response |
|---|---|
| Salesperson calls `/api/team` | 403 |
| No sign-in | 401 |
| `page` below 1 or not a number | 422 naming `page` |
| Salesperson reads another's lead history | 404 |
| PUT, PATCH or DELETE on an entry | 405 |
| Direct UPDATE, DELETE or TRUNCATE in the database | Refused by the trigger (BR5.11) |
| Change to `lead_id` on any follow-up, or to `completed_at` on a terminal follow-up | Refused by the trigger (BR5.12) |
| Lead id that does not exist | 404, the same as another salesperson's lead (BR5.7) |

## 9. Screens

- Team page: one row per salesperson with the name, Overdue count and weekly Done count; the window dates shown in Dhaka time; a plain text message when the list is empty. Single column at 375 px.
- History screen: the entries in order, each with the actor, the Dhaka time and its facts. Keyboard order follows the list.

## 10. Out of scope

- Any new feature beyond the stories: notes, messages, quotations, teams, automatic assignment.
