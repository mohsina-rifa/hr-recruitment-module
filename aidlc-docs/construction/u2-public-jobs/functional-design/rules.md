# Business Rules — u2-public-jobs

BMAD agent: Architect (Winston)

The rules this Unit implements, from `stories.md` (US2.1–US2.5), `requirements.md`, `components.md`, `contract-summary.md`, the SRS v1.1 and the answers in `functional-design-questions.md`. Every time-dependent rule takes `now` as an argument and uses the one `core/time` helper set.

```yaml
rules:
  - id: BR1.1
    statement: "A job is open only while it is published, before its deadline cutoff, and not full."
    category: calculation
    applies_to: "job_is_open(job, now, hired)"
    trigger: "every public read and every apply"
    logic: "IF status = published AND now < 18:00 UTC on deadline D (00:00 Dhaka on D+1) AND hired < openings THEN open ELSE closed"
    violation: "closed jobs are left out of the public list; apply answers 409 conflict"
    source: [FR1.2, FR1.3, FR1.4, NFR2]
  - id: BR1.2
    statement: "A closed job gives one reason in words."
    category: calculation
    applies_to: "job open state"
    trigger: "job page"
    logic: "IF status = closed THEN closed_by_recruiter; ELSE IF now >= cutoff THEN deadline_passed; ELSE IF hired >= openings THEN full"
    violation: "none"
    source: [FR2.7, NFR11]
  - id: BR1.3
    statement: "No background job closes jobs; the state is computed at read time."
    category: policy
    applies_to: "Jobs"
    trigger: "any read after the cutoff"
    logic: "IF the cutoff has passed THEN the job reads as closed even though nothing changed it"
    violation: "none"
    source: [FR1.2, FR1.7]
  - id: BR1.4
    statement: "Closing stops new applications only."
    category: policy
    applies_to: "pipeline, interviews and offers of a closed job"
    trigger: "any staff action on applicants of a closed job"
    logic: "IF a job is closed THEN applying is refused, but moves, interviews and offers for existing applicants continue (built in U4–U6)"
    violation: "none"
    source: [FR1.7]
  - id: BR2.1
    statement: "The public list shows only open jobs, newest published first, ties by id."
    category: constraint
    applies_to: "GET /api/v1/public/jobs and the job list page"
    trigger: "list request"
    logic: "IF a job is open (BR1.1) THEN list it, ordered by published_at descending then id descending. The open test runs in the database before paging (status, deadline cutoff, and hired < openings through one grouped count), never job by job, so the total and the page stay correct and cheap when U4 makes hired real"
    violation: "none"
    source: [FR2.1]
  - id: BR2.2
    statement: "The public list is paged."
    category: validation
    applies_to: "page, page_size"
    trigger: "list request"
    logic: "IF page < 1 THEN 422 naming page; IF page_size < 1 or > 100 THEN 422 naming page_size; default page 1, page_size 20; the answer carries the total count"
    violation: "422 validation_error"
    source: [FR2.1, NFR8]
  - id: BR2.3
    statement: "Only one sort order is offered."
    category: validation
    applies_to: "ordering"
    trigger: "list request"
    logic: "IF ordering is given and is not -published_at THEN 422 naming ordering"
    violation: "422 validation_error"
    source: [FR2.6]
  - id: BR3.1
    statement: "Keyword search matches title or description as plain text, ignoring case, in Bangla and English."
    category: calculation
    applies_to: "q"
    trigger: "list request with q"
    logic: "IF q is given THEN NFC-normalise it and list jobs whose NFC-normalised title or description contains it, ignoring letter case; q is always a parameter, never query syntax"
    violation: "none"
    source: [FR2.2, FR2.3, NFR4]
  - id: BR3.2
    statement: "The keyword is at most 100 characters."
    category: validation
    applies_to: "q"
    trigger: "list request"
    logic: "IF q is longer than 100 characters THEN 422 naming q"
    violation: "422 validation_error"
    source: [FR2.3, NFR14]
  - id: BR3.3
    statement: "Department and location filters match exactly, ignoring case, and are offered from the values open jobs have."
    category: calculation
    applies_to: "department, location"
    trigger: "list request"
    logic: "IF department or location is given THEN list only jobs whose value equals it ignoring case; both given means both must match; the server-rendered page offers each as a list of the distinct values among open jobs, read from the same open-job query; these lists are page content, not a field of the public API"
    violation: "none"
    source: [FR2.4]
  - id: BR3.4
    statement: "Employment type must be permanent or contract."
    category: validation
    applies_to: "employment_type"
    trigger: "list request"
    logic: "IF employment_type is given and not permanent or contract THEN 422 naming employment_type"
    violation: "422 validation_error"
    source: [FR2.4]
  - id: BR3.5
    statement: "The salary filter keeps jobs whose range overlaps the searched range; either end may be given alone."
    category: calculation
    applies_to: "salary_min, salary_max"
    trigger: "list request"
    logic: "IF salary_min is given THEN keep jobs with job.salary_max >= salary_min; IF salary_max is given THEN keep jobs with job.salary_min <= salary_max"
    violation: "none"
    source: [FR2.5]
  - id: BR3.6
    statement: "The searched salary range must be valid."
    category: validation
    applies_to: "salary_min, salary_max"
    trigger: "list request"
    logic: "IF either is negative or not a whole number, or both are given and salary_min > salary_max THEN 422 naming the salary field"
    violation: "422 validation_error"
    source: [FR2.5]
  - id: BR3.7
    statement: "The search state lives in the URL."
    category: policy
    applies_to: "job list page"
    trigger: "search, filter, sort or page change"
    logic: "IF the job seeker searches THEN the form submits by GET so every field is in the query string, and the page re-fills the form from it"
    violation: "none"
    source: [FR2.6]
  - id: BR4.1
    statement: "A public job page shows any published job, open or closed; drafts and unknown ids are 404."
    category: authorization
    applies_to: "GET /api/v1/public/jobs/{id} and the job page"
    trigger: "job page request"
    logic: "IF the job is draft or does not exist THEN 404 with a link back to the list; ELSE show all details with is_open and closed_reason"
    violation: "404"
    source: [FR2.7, FR1.1]
  - id: BR4.2
    statement: "A closed or full job shows a notice in words and no apply form."
    category: policy
    applies_to: "job page"
    trigger: "job page of a job that is not open"
    logic: "IF not open THEN show the full details, a notice at the top (for example 'Applications closed on 14 June' or 'All openings are filled') and no apply form; ELSE show the apply form"
    violation: "none"
    source: [FR2.7, NFR11]
  - id: BR4.3
    statement: "Job text is always shown as plain text."
    category: constraint
    applies_to: "every public page"
    trigger: "rendering"
    logic: "IF job text contains markup THEN it is escaped and shown as text; no script runs"
    violation: "none"
    source: [NFR5]
  - id: BR4.4
    statement: "Public pages are complete without JavaScript and show a plain error page on failure."
    category: policy
    applies_to: "job list and job page"
    trigger: "page request"
    logic: "IF JavaScript is off THEN list, filters, pager and job page still work (server-rendered); IF the server fails THEN a plain error page, never a blank page or stack trace"
    violation: "500 error page"
    source: [NFR11, NFR8]
  - id: BR5.1
    statement: "A recruiter can close a published job now."
    category: policy
    applies_to: "POST /api/v1/jobs/{id}/close"
    trigger: "close"
    logic: "IF status = published THEN under the job row lock set status = closed and write audit job.closed with actor and time in the same transaction; IF status is draft or closed THEN 409 conflict"
    violation: "409"
    source: [FR1.1]
  - id: BR5.2
    statement: "A recruiter can reopen a closed job with a new deadline."
    category: policy
    applies_to: "POST /api/v1/jobs/{id}/reopen"
    trigger: "reopen"
    logic: "IF the job is published or closed AND not open (BR1.1: status closed, past its cutoff, or full) THEN under the job row lock check BR5.3 and BR5.4, set status = published, the new deadline (and openings if given) and published_at = now so it lists as a fresh post, and write audit job.reopened with actor, time and, for status, deadline and (when it changed) openings, both the previous and the new value, in the same transaction; IF the job is draft or open THEN 409 conflict. A full job whose openings are not raised therefore gets 422 openings from BR5.4, not 409"
    violation: "409"
    source: [FR1.5]
  - id: BR5.3
    statement: "The new deadline is today or later in Dhaka."
    category: validation
    applies_to: "reopen deadline"
    trigger: "reopen"
    logic: "IF deadline is missing or deadline < dhaka_date(now) THEN 422 naming deadline and the job stays closed"
    violation: "422 validation_error"
    source: [FR1.5]
  - id: BR5.4
    statement: "Reopen needs openings left; an optional new openings is checked against hired + reserved."
    category: constraint
    applies_to: "reopen openings"
    trigger: "reopen"
    logic: "LET n = the new openings if given ELSE the current openings; IF n < 1 OR n <= hired OR n < hired + reserved THEN 422 naming openings and the job stays closed"
    violation: "422 validation_error"
    source: [FR1.5, FR6.6]
  - id: BR5.5
    statement: "Only recruiters close and reopen, and the checks run in a fixed order."
    category: authorization
    applies_to: "close, reopen"
    trigger: "close or reopen"
    logic: "Checks in order: IF not signed in THEN 401 not_authenticated; IF the user is an interviewer THEN 403 forbidden; IF the CSRF token is missing or wrong THEN 403 csrf_failed; IF the job does not exist THEN 404 not_found; THEN take the job row lock; IF the state does not allow it THEN 409 conflict; IF a field is invalid THEN 422 naming it. Nothing changes on any refusal"
    violation: "401, 403"
    source: [FR7.2]
  - id: BR6.1
    statement: "The seed adds closed jobs through the Jobs services."
    category: policy
    applies_to: "seed"
    trigger: "first start with SEED_ON_START=true and no jobs"
    logic: "IF the seed creates jobs THEN it also creates one job closed by hand and one past its deadline, through the same services; IF any job already exists THEN the seed adds, changes and deletes no job, so a second run, or a run on a database seeded by an earlier version, leaves it as it was (a fresh database, for example after docker compose down -v, gets the full seed)"
    violation: "none"
    source: [FR8]
```

## Rules summary

| Group | Rules | Stories |
|---|---|---|
| Open state | BR1.1–BR1.4 | US2.1, US2.3, US2.4 |
| Public list | BR2.1–BR2.3 | US2.1 |
| Search and filters | BR3.1–BR3.7 | US2.2, US2.3 |
| Job page | BR4.1–BR4.4 | US2.1, US2.3 |
| Close and reopen | BR5.1–BR5.5 | US2.5 |
| Seed | BR6.1 | US2.1 |
