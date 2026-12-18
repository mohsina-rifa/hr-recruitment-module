# Frontend Components — u4-pipeline-screen

BMAD agent: Architect (Winston)

This screen follows the U2 recruiter jobs panel (Q1 A):
- server-rendered templates with real links and a GET filter form;
- an Alpine.js component, from the vendored CSP build, adds fetching, the dialog and the history panel;
- all API calls go through the shared `api.js` helpers, which add CSRF and read the one error body.

## Hierarchy

```text
recruiter/base.html            header nav: Jobs | Applicants (current page marked in text, not colour only)
└─ recruiter/applicants.html   page, x-data="applicantsPanel"
   ├─ step counts              list of 7 steps with counts and total (job filter only)
   ├─ filter form              job (select), step (select), sort (newest | oldest); GET form, updates the link
   ├─ status region            aria-live: "Loading applicants…", empty state, error message
   ├─ applicants table         name, job, step (text), applied date (Dhaka), actions: History, Move
   ├─ pager                    previous / next links keeping filters
   ├─ move dialog              <dialog>: allowed moves as radio buttons, reason textarea, Send, Cancel, message beside control
   └─ history panel            <dialog> or side region: moves list (Dhaka time, recruiter, from → to, reason), pager, CV link, Move button
```

## State (Alpine `applicantsPanel`)

| State | Meaning |
|---|---|
| `filters` | `{job, step, sort, page}` read from and written to the link |
| `rows`, `counts`, `total`, `paging` | the last good answer from `GET /api/v1/applications` |
| `loading`, `loadError` | panel load state; old rows are marked `aria-busy` and not current while loading |
| `dialog` | `{open, row, choice, reason, sending, message, fieldErrors}` |
| `history` | `{open, row, entries, page, loading, error}` |

## Interaction flows

- **Filter or page change**: the link is updated and `loading` is set to true. Then `GET /api/v1/applications` replaces the rows, counts and paging. An empty result shows "No applicants match these filters." A 500 shows "The applicants could not be loaded. Please try again." (AC4.1.7, AC4.1.12, AC4.1.13).
- **Move**:
  - "Move" opens the dialog with the row's `allowed_moves` only.
  - Choosing a move shows the reason field, marked "(required)" when `reason_required` is true.
  - Send posts `{to_step, reason, version}` and disables both buttons while sending (AC4.1.10).
  - On 200, the row is updated and the counts refetched.
  - On 409 or 422, the message appears beside the moves or the reason field, and the dialog stays open (AC4.6.4). For a 409, the row is refreshed from `current_step` and `allowed_moves`.
  - On 500, a plain error appears and the row is unchanged (AC4.1.11).
- **History**: "History" opens the panel and loads `GET /api/v1/applications/{id}/history`. With no moves it says "No moves have been made yet." (AC4.7.7). Entries are paged.
- **CV**: a link to `/api/v1/applications/{id}/cv`. The browser downloads it as an attachment.

## Form validation shown on the client

Only as a convenience; the server decides:
- a move must be chosen;
- the reason is required when the chosen move needs one;
- the reason is at most 500 characters, with a counter.

## Accessibility and layout

- Every control has a real label. Steps are written in words, never shown by colour alone.
- Both dialogs trap focus, close with Escape, and return focus to the button that opened them.
- The status region is `aria-live="polite"`.
- The table becomes stacked rows below 600 px, so it stays readable on a phone. No emoji is used as an icon.
