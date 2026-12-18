# Functional Specification — u4-pipeline-screen

BMAD agent: Architect (Winston)

U4 implements US4.1–US4.9 from `stories.md`. It also closes AC2.4.5 (US2.4), AC3.2.2 (US3.2) and AC3.2.3 (US3.2), which earlier Units deferred. Data shapes are defined in `entities.md` and decision logic in `rules.md`. This file is the source of truth for the workflows and the step state machine. Answers Q1–Q5 are all A:
- the screen follows the U2 jobs-panel pattern;
- one Move dialog per applicant;
- counts follow the job filter only;
- history opens in a panel on the same screen;
- the list shows the newest applicants first.

## Workflows

### W1 — Move an applicant (API, US4.2–US4.6, US4.8)

`POST /api/v1/applications/{id}/moves` with body `{to_step, reason?, version}`.

1. **Sign-in and CSRF** (BR4.1):
   - not signed in → 401;
   - interviewer → 403;
   - CSRF token missing or wrong → 403 `csrf_failed`.
2. **Application exists**: an unknown id → 404.
3. **Field checks, all at once**, before any lock:
   - `to_step` missing or unknown → 422 naming `to_step` (BR1.5);
   - `version` missing or not a positive integer → 422 naming `version`;
   - reason longer than 500 characters → 422 naming `reason` (BR1.3).
4. **Locks**: lock the application's job row, then the application row, in the C9 order (BR2.2). A lock timeout or deadlock at any point up to commit rolls everything back and answers 409 `try_again` (BR2.3).
5. **Stale version**: if `version` differs from the stored version → 409 `conflict` with `current_step` and `allowed_moves` (BR2.1).
6. **Move allowed**: if `to_step` is not in `allowed_moves(step, rejected_from)` → 409 `conflict` with `current_step` and `allowed_moves` (BR1.4, BR1.6, BR1.7).
7. **Reason present**: if the move's kind needs a reason and none was given → 422 naming `reason` (BR1.2). This check needs the current step, so it runs after step 6.
8. **Gates**: Interview → Offer needs `has_completed_interview`, and Offer → Hired needs `has_accepted_offer`; otherwise 409 `conflict` with an explaining message (BR1.8). In U4 both gates are the temporary versions, which answer false (BR5.1).
9. **Apply the move** (BR2.4, BR1.6):
   - set the new step and `rejected_from`, and raise `version` by 1;
   - write one `PipelineEvent`;
   - write the audit entry `application.moved`;
   - run the side effects (BR5.2): `cancel_scheduled(application_id, actor, now)` when leaving Interview, and `withdraw_open_offer(application_id, actor, now)` on a move to Rejected or Withdrawn or from Offer to Interview.
10. **Commit and answer** 200 with the updated applicant: id, step, `rejected_from`, version and `allowed_moves`.

Any refusal from step 2 onward leaves the applicant and the history unchanged (AC4.6.3). The job's open state is never checked (BR1.9, AC2.4.5).

```text
move(application_id, actor, now, to_step, reason, version):
  check fields                      # 422 before locks
  with locked():                    # lock timeout → TryAgain → 409 try_again
    lock_job(app.job_id); app = get_for_update(application_id)
    if version != app.version: refuse(409, app)
    move = allowed_moves(app.step, app.rejected_from).get(to_step) or refuse(409, app)
    if move.reason_required and not reason: invalid(reason)
    check gates; apply; record event and audit; side effects
```

### W2 — List applicants with counts (API, US4.1)

`GET /api/v1/applications?job=&step=&sort=newest|oldest&page=&page_size=`

1. Sign-in check (BR4.1).
2. Validate the filters (BR4.3):
   - `page_size` outside 1–100 → 422 naming `page_size` (AC4.1.8);
   - a `job` that is not a positive integer, or an unknown `step` or `sort` → 422 naming that field;
   - a well-formed job id that does not exist gives an empty list, not an error.
3. Select the applications matching `job` and `step`. Sort newest first by default, or oldest first when asked, always with id as the tiebreaker (AC4.1.4).
4. Page the list. A page past the end falls back to page 1, as in U2.
5. Count applicants per step for the job filter only, ignoring the step filter and paging (BR4.4).
6. Answer 200 with:
   - `results`: each row has id, full_name, job `{id, title}`, step, `rejected_from`, applied date (`created_at`), version and `allowed_moves` (BR4.5);
   - the paging fields;
   - `counts`: all seven steps;
   - `total`.

### W3 — Read history (API, US4.7)

`GET /api/v1/applications/{id}/history?page=&page_size=`

Check sign-in (an interviewer gets 403, AC4.7.5) and that the application exists (404 if not). Then list its moves oldest first, id as the tiebreaker, at most 100 per page (BR3.1). Each entry has id, actor `{id, name}`, from_step, to_step, reason and `created_at` in UTC. An applicant with no moves gets an empty list, and the screen says no moves have been made (AC4.7.7). Any other method on the history address answers 405 (AC4.7.3).

### W4 — Download a CV (API, US4.9)

`GET /api/v1/applications/{id}/cv`

Check sign-in: not signed in → 401, interviewer → 403. An unknown application, or a stored file that is missing, → 404. The file is streamed from `PRIVATE_MEDIA_ROOT/cvs/<cv_file>` with these headers (BR4.2):
- the content type for its `cv_type`;
- `Content-Disposition: attachment` with `cv_original_name`, including a UTF-8 `filename*`;
- `Cache-Control: private, no-store`;
- `X-Content-Type-Options: nosniff`.

The download is logged without the applicant's name or email.

### W5 — Recruiter applicants panel (page, US4.1, US4.6, US4.7, US4.9)

`GET /recruiter/applicants?job=&step=&sort=&page=`, a recruiter-only page. Not signed in → redirect to sign-in; interviewer → 403.

1. **First render**: the server renders the first page from the same selectors as W2: counts, rows, filters and pager. With JavaScript off, the list, filters and pager still work as links and a GET form (Q1 A, as U2).
2. **Filters and paging**: with JavaScript on, Alpine fetches W2 when a filter or page changes and updates the link. While it waits, it shows "Loading applicants…" and marks the old rows as not current (AC4.1.12). An empty result shows the empty state (AC4.1.7); a 500 shows a plain error message, never a blank panel (AC4.1.13).
3. **Move dialog** (Q2 A): each row whose `allowed_moves` is not empty has a "Move" button. A Hired or Withdrawn row has none (AC4.1.6).
   - The dialog lists only that applicant's allowed moves, labelled by kind: "Forward to Screening", "Back to Applied", "Reject", "Withdraw", "Undo rejection (back to Screening)".
   - Picking one shows the reason field, marked required when `reason_required` is true.
   - Sending disables the buttons and shows "Moving…" (AC4.1.10).
   - On 200, the row is updated from the answer and the counts are refetched.
   - On 409 or 422, the message appears beside the move control and the dialog stays open (AC4.6.4). For a 409, the row's step, version and allowed moves are refreshed from the body, so the next try is correct.
   - On 500, a plain error appears and the row is unchanged (AC4.1.11).
   - The dialog is keyboard-usable: focus moves into it, Escape closes it, and focus returns to the button.
4. **History panel** (Q4 A): a "History" button in each row opens a panel on the same screen. It loads W3, shows each move in Dhaka time with its recruiter and reason, and pages beyond 100 entries. It offers the CV link (W4) and the Move button.
5. **Navigation**: the recruiter header links "Jobs" (`/recruiter/`) and "Applicants" (`/recruiter/applicants`).

### W6 — Seed (BR6.1)

The seed command calls the Applications seed after U3's applications exist. If no `PipelineEvent` exists, it moves seeded applications as the seeded recruiter:
- one to Screening;
- one to Interview, through Screening;
- one to Rejected, with a reason;
- one to Withdrawn, with a reason.

A second run changes nothing.

## Step state machine

```mermaid
stateDiagram-v2
    [*] --> applied: apply (U3)
    applied --> screening: forward
    screening --> interview: forward
    interview --> offer: forward (completed interview, U5)
    offer --> hired: forward (accepted offer, U6)
    screening --> applied: back + reason
    interview --> screening: back + reason
    offer --> interview: back + reason
    applied --> rejected: reject
    screening --> rejected: reject
    interview --> rejected: reject
    offer --> rejected: reject
    rejected --> applied: undo + reason (if rejected_from = applied)
    rejected --> screening: undo + reason (if rejected_from = screening)
    rejected --> interview: undo + reason (if rejected_from = interview)
    rejected --> offer: undo + reason (if rejected_from = offer)
    applied --> withdrawn: withdraw + reason
    screening --> withdrawn: withdraw + reason
    interview --> withdrawn: withdraw + reason
    offer --> withdrawn: withdraw + reason
    hired --> [*]
    withdrawn --> [*]
```

Text version of the diagram:
- The main path is Applied → Screening → Interview → Offer → Hired. Each step goes forward one, or back one with a reason.
- Any active step can go to Rejected, or to Withdrawn with a reason.
- Rejected goes only back to the step it came from, with a reason.
- Hired and Withdrawn are final.

## Entity relationships (derived from `entities.md`)

```mermaid
erDiagram
    JOB ||--o{ APPLICATION : "has"
    APPLICATION ||--o{ PIPELINE_EVENT : "has moves"
    USER ||--o{ PIPELINE_EVENT : "makes"
```

Text version of the diagram: a Job has many Applications, an Application has many PipelineEvents, and a User (recruiter) makes many PipelineEvents.

## Rules summary (derived from `rules.md`)

- **Moves** (BR1.1–BR1.9):
  - forward one step; back one step with a reason;
  - reject from any active step, which remembers the step;
  - undo a rejection to exactly that step, with a reason;
  - withdraw with a reason;
  - Hired and Withdrawn are final;
  - Offer needs a completed interview, and Hired needs an accepted offer;
  - a closed job never blocks a move.
- **Concurrency** (BR2.1–BR2.4):
  - a stale version answers 409;
  - locks are taken job first, then application;
  - a lock timeout answers 409 `try_again`;
  - the move, version, history entry and audit entry are written in one transaction.
- **History** (BR3.1–BR3.2): append-only, oldest first, paged at most 100; stored in UTC and shown in Dhaka time.
- **Access and screen** (BR4.1–BR4.5):
  - recruiters only;
  - the CV downloads as an attachment;
  - the list is paged and filtered in the link, with a stable sort;
  - counts follow the job filter only;
  - every row carries its allowed moves.
- **Cross-unit** (BR5.1–BR5.3):
  - temporary interview and offer checks until U5 and U6;
  - side effects run inside the move's transaction;
  - `hired_count` counts Hired applicants.
- **Seed** (BR6.1): moves a few applicants, once.

## Notes

- **Interview → Offer and Offer → Hired in U4.** Both moves are listed as allowed, but the temporary gates answer false. So in U4 they always answer 409 with the explaining message. U5 and U6 replace the gates, and AC4.6.5 and AC4.6.6 are tested there.
- **Closing carried criteria:**
  - AC2.4.5 is tested by moving applicants of a job that closed at its deadline.
  - AC3.2.2 and AC3.2.3 are tested on an open job by rejecting or withdrawing an applicant through W1 and then applying again, which answers 409 `duplicate_application`. On a closed job, U3's open check would answer 409 `conflict` first, so the job must be open.
- **Temporary checks:** U4 creates the Interviews area skeleton and `offers/services.py` for the temporary functions of BR5.1, with the contract signatures from C7 and C8 (`application_id`), and adds both to the ADR-002 import-cycle test.
  - The `hired_count` integration test sets applications to Hired directly, as `unit-of-work.md` states.
- **Deferred:**
  - AC4.3.6 is completed in U5: cancelling a scheduled interview on a back move.
  - AC4.4.2 is completed in U5: rejecting from Offer. Offer is unreachable in U4.
  - AC4.6.5 is completed in U5.
  - AC4.6.6 is completed in U6.
