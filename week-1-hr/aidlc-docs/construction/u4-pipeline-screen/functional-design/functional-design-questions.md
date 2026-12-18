# Functional Design Questions — u4-pipeline-screen

Settled already by the stories, the contracts and earlier Units, so not asked here: the seven steps and their allowed moves (BR6); a reason is required to go back, undo a rejection or withdraw, and is optional going forward; reasons are at most 500 characters; every move goes through one `POST /applications/{id}/moves` with `to_step`, `reason` and `version`; a stale version or a move not allowed answers 409 with `current_step` and `allowed_moves`; history is append-only and paged at most 100; the CV downloads as an attachment with its original name, for recruiters only; lock order job → application and a lock timeout answers 409 `try_again`.

## Q1. How should the recruiter screen be built?

A. Like the U2 jobs panel: a server-rendered page whose first rows come in the HTML, with Alpine fetching the API for filters, paging and moves (same pattern, same tests)
B. A page that loads empty and fetches everything from the API after load
C. Fully server-rendered with plain forms for every move, no JavaScript
X. Other (please specify)

[Answer]: A

## Q2. How should a recruiter choose a move?

A. One "Move" button per row opens a dialog listing only the allowed moves for that applicant; picking one shows the reason field, marked required when the move needs it
B. A separate button for each allowed move directly in the row (Forward, Back, Reject, Withdraw, Undo), each opening a small dialog
C. A step drop-down in the row that sends the move on change
X. Other (please specify)

[Answer]: A

## Q3. Where should the step counts come from when a filter is set?

A. Counts follow the job filter only (so the recruiter still sees every step's count for that job, and they add up to that job's total); the step filter narrows the list but not the counts
B. Counts follow every filter, so with a step filter only that step has a count
C. Counts always cover all applicants on all jobs
X. Other (please specify)

[Answer]: A

## Q4. Where should a recruiter read an applicant's history?

A. In a panel that opens from the applicant's row on the same screen, with the CV link and the move button beside it
B. On a separate applicant page with its own address
C. Inside the move dialog, below the moves
X. Other (please specify)

[Answer]: A

## Q5. What should the default order of the applicants list be?

A. Newest applied date first, with the application id as the tiebreaker; the recruiter can switch to oldest first
B. Oldest applied date first (who has waited longest), with the id as the tiebreaker; the recruiter can switch to newest first
C. Grouped by step, then newest first
X. Other (please specify)

[Answer]: A
