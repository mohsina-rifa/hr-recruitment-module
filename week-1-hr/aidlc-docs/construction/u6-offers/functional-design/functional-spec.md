# Functional Specification — u6-offers

BMAD agent: Architect (Winston)

U6 implements US6.1–US6.10 from `stories.md`. It also completes:
- AC1.1.2 (seed);
- AC2.3.5 and AC2.5.3 (a full job);
- AC4.6.6 (Offer → Hired).

Workflows and state machines are defined here. `entities.md` and `rules.md` are the source of truth for data and rules.

Lock order, always: job → application → offer (contract C9 lock_order). Every write runs inside `locked()` (5 s lock timeout; a timeout or deadlock answers 409 `try_again`).

Before each direct offer write (W1–W5), a separate committed transaction stores any Sent offer of the application past its cutoff as Expired (BR5.4). A later 409 then never rolls back that expiry, and an expired offer never blocks a new one.

Refusals use the existing `core.errors` codes only: `conflict` with a message saying why (no opening left, offer expired, wrong status), `open_offer_exists` (from the `one_open_offer` constraint), `validation_error` naming the field, `not_found`, and `try_again`. No new code is added.

**Decision recorded at this stage (Q5 A):** FR6.2 and AC6.1.1 say the offer "takes the job's current salary". A job's salary is a range, and the offer stores one figure, so the recruiter enters the salary inside the job's current range. The employment type is still taken from the job. AC6.1.1 is met by a salary inside the current range.

## Workflows

### W1 Create an offer (US6.1, US6.2, US6.7)
0. Settle expiry first (BR5.4).
1. Check the role (BR1.1) and the request fields: `salary` and an optional `expires_on`.
2. Lock the job row, then the application row.
3. Check that the step is Offer (BR1.2) and the salary is inside the job's current range (BR1.3).
4. Check for an open offer (BR6.1).
5. Insert the Offer as Draft, with the job's current type and `snapshot_differs` (BR2.1). Copy the clauses into OfferClauses (BR1.4).
6. Audit `offer.created`. Answer 201 with the offer, its warnings and its letter clauses.
7. Under a race, the `one_open_offer` constraint answers 409 `open_offer_exists`.

**Test note (AC6.9.3):** after a hire, check that `hired_count + reserved_count` equals 2 for 2 openings, 1 hired and the hired applicant's Accepted offer, not 3.

### W2 Change a Draft's expiry date (AC6.3.4, AC6.3.5)
0. Settle expiry first (BR5.4).
1. Lock the job, then the application, then the offer.
2. Apply BR3.1, save, and audit `offer.updated` with the old and new dates.

### W3 Send (US6.3, US6.6)
0. Settle expiry first (BR5.4).
1. Lock the job, then the application, then the offer.
2. Apply BR3.2, then BR3.3, counting with the real `hired_count` and `reserved_count(now)`.
3. Set Sent and `sent_at`. Audit `offer.sent`.
4. The send step in the panel shows the snapshot warning again before the recruiter confirms (AC6.2.4).

### W4 Record the response (US6.4, US6.5)
1. Lock the job, then the application, then the offer.
2. Settle expiry first (BR5.4): an offer past its cutoff is stored Expired and audited in its own committed transaction. Then apply BR4.1: an offer that is not Sent answers 409 `conflict` saying it has expired. Otherwise store Accepted or Declined with `responded_at`.
3. Audit `offer.responded`.

### W5 Withdraw directly (AC6.10.7)
0. Settle expiry first (BR5.4). A Sent offer past its cutoff is stored Expired, and the withdrawal then answers 409 `conflict`, because Expired is final.
1. Lock the job, then the application, then the offer.
2. Apply BR8.2. Store Withdrawn with `withdrawn_at`, and audit `offer.withdrawn` with the reason.

### W6 Pipeline side effects (US6.9, US6.10, AC4.6.6)
The pipeline already locks the job and the application.
- **Moving to Rejected or Withdrawn, or from Offer back to Interview:** the pipeline calls `withdraw_open_offer` (BR8.1) in the same transaction.
- **Offer → Hired:** the pipeline calls `has_accepted_offer` (BR7.1). After the hire, `job_is_open` reads the real counts, so the job reads Closed when full (BR7.2).
- **Undoing a rejection:** this never restores a withdrawn offer.

### W7 Read and print (US6.8, AC6.7.6, AC6.1.7–AC6.1.10)
- **Panel:** the Applicants page offers panel lists one application's offers through `GET /applications/{id}/offers`.
- **Offers page:** `/recruiter/offers?job={id}` (the same query-string pattern as the Applicants page) pages a job's offers through `GET /api/v1/offers?job={id}&status=&page=&page_size=`.
- **Expiry on read:** every read applies BR5.1, so an offer past its cutoff shows as Expired.
- **Panel states:** the panel shows loading, empty, "no offers yet" (with the Create action at Offer) and error states (BR9.5).
- **Letter:** `/offers/{id}/letter` is server-rendered and printable (BR9.3).

### Endpoints

| Method and path | Who | Body | Success | Refusals |
|---|---|---|---|---|
| `POST /api/v1/applications/{id}/offers` | recruiter | `salary`, optional `expires_on` | 201 offer with `warnings[]` and `clauses[]` | 401, 403, 404, 409 `conflict` (step), 409 `open_offer_exists`, 422 `salary` / `expires_on` |
| `GET /api/v1/applications/{id}/offers` | recruiter | `page`, `page_size` ≤ 100 | 200 paged offers, newest first | 401, 403, 404, 422 `page_size` |
| `GET /api/v1/offers?job={id}&status=` | recruiter | `page`, `page_size` ≤ 100 | 200 paged offers of the job, newest first (Offers page) | 401, 403, 422 `job` / `status` / `page_size` |
| `GET /api/v1/offers/{id}` | recruiter | — | 200 offer with warnings and clauses | 401, 403, 404 |
| `PATCH /api/v1/offers/{id}` | recruiter | `expires_on` only | 200 | 401, 403, 404, 409 `conflict` (not Draft), 422 |
| `POST /api/v1/offers/{id}/send` | recruiter | — | 200 Sent | 401, 403, 404, 409 `conflict` (status, no opening), 422 `expires_on` |
| `POST /api/v1/offers/{id}/response` | recruiter | `response` accepted / declined | 200 | 401, 403, 404, 409 `conflict` (not Sent, expired), 422 `response` |
| `POST /api/v1/offers/{id}/withdraw` | recruiter | `reason` | 200 Withdrawn | 401, 403, 404, 409 `conflict`, 422 `reason` |
| `GET /api/v1/clauses` | recruiter | — | 200 the catalogue, read-only, by group and position | 401, 403 |
| `GET /offers/{id}/letter` | recruiter (page) | — | 200 HTML letter | redirect to sign-in, 403, 404 page |

The offer answer fields are: `id`, `application`, `salary`, `employment_type`, `status` (the expired view applied), `expires_on`, `sent_at`, `responded_at`, `withdrawn_at`, `snapshot_differs`, `warnings[]` (each with `field`, `applied` and `now`), `clauses[]` (each with `title`, `body` and `position`), and `created_at`. Dates are given in Dhaka time.

**Contract addition:** the contract's u6 list names `/applications/{id}/offers`, `/offers/{id}`, the send, response, withdraw and letter paths, and `/clauses`. This design adds `GET /offers?job=&status=` on the existing `/offers` resource, for the Offers page the person chose (Q1 A, AC6.7.6). The OpenAPI document lists every endpoint above.

### W8 Openings edit and reopen (AC6.6.5–AC6.6.7, AC2.5.3)
JobService already takes the job row lock first. It now counts with the real `reserved_count(now)`, applies BR5.3 to openings edits, and applies BR7.2 to reopen.

### W9 Seed (AC1.1.2)
`seed_offers` runs in the seed command's atomic block, after `seed_interviews`:
- it adds the clause catalogue (common, permanent and contract clauses, in Bangla and English) when the catalogue is empty;
- when no offer exists yet, it takes the seed applicant whom `seed_interviews` left at Interview with a Completed interview, moves them to Offer through `PipelineService` (allowed, because they have a Completed interview), then creates and sends one offer through OfferService;
- a second run changes nothing.

The seed runs in one atomic block, so BR5.4's settle step runs inside it with no separate commit. The seed sends its offer with a future expiry date, so nothing needs settling.

## Offer state machine

```mermaid
stateDiagram-v2
  [*] --> draft: create
  draft --> draft: change expires_on
  draft --> sent: send (expiry ok, opening left)
  draft --> withdrawn: withdraw / pipeline
  sent --> accepted: response accepted (before cutoff)
  sent --> declined: response declined
  sent --> expired: cutoff passed (on read or write)
  sent --> withdrawn: withdraw / pipeline
  accepted --> withdrawn: withdraw / pipeline
  declined --> [*]
  expired --> [*]
  withdrawn --> [*]
```

Text fallback:
- draft goes to sent or withdrawn;
- sent goes to accepted, declined, expired or withdrawn;
- accepted goes to withdrawn;
- declined, expired and withdrawn are final.

## Entity relationships (derived from entities.md)

```mermaid
erDiagram
  APPLICATION ||--o{ OFFER : has
  OFFER ||--|{ OFFERCLAUSE : contains
  CLAUSE ||--o{ OFFERCLAUSE : "copied into"
  USER ||--o{ OFFER : creates
```

Text fallback:
- an Application has many Offers, at most one open;
- an Offer contains its OfferClauses;
- each OfferClause is copied from one Clause;
- a User creates Offers.

## Rules summary (derived from rules.md)

| Rules | What they cover |
|---|---|
| BR1.x | access, create, the letter |
| BR2.1 | the snapshot warning |
| BR3.x | sending |
| BR4.x | responses |
| BR5.x | expiry and counts |
| BR6.1 | one open offer |
| BR7.x | hiring and full jobs |
| BR8.x | withdrawals |
| BR9.x | audit, paging and the letter page |
