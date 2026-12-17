# Frontend Components — u2-public-jobs

BMAD agent: Architect (Winston)

From `functional-spec.md` screens and the US2.x criteria.

## Public pages (server-rendered, no JavaScript needed)

| Component | Contents | State and validation | API |
|---|---|---|---|
| JobSearchForm | keyword text (max 100), department list, location list, type list, salary min, salary max, submit | GET form; re-filled from the URL; each 422 message beside its field | `GET /api/v1/public/jobs` contract, rendered on the server |
| JobResultList | one card per job: title, department, location, type, salary range, deadline | empty state "No open jobs match your search" | same |
| Pager | previous, page numbers, next as links keeping the query | keyboard reachable | same |
| JobDetail | all job fields | closed or full notice at top in words; apply form slot only when open | `GET /api/v1/public/jobs/{id}` |
| NotFoundPage | message and link back to `/` | 404 | — |
| ErrorPage | plain message | 500, no stack trace | — |

## Recruiter jobs panel additions (Alpine CSP, from U1)

| Component | Contents | State and validation | API |
|---|---|---|---|
| CloseJobAction | "Close now" button on published jobs, confirm step | 409 shown as a message; button hidden for draft and closed | `POST /api/v1/jobs/{id}/close` |
| ReopenJobForm | deadline date, optional openings | 422 `deadline` or `openings` beside the field; 409 as a message | `POST /api/v1/jobs/{id}/reopen` |
