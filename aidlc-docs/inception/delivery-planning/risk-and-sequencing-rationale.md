# Risk and Sequencing Rationale

BMAD agent: Product Owner (Sarah)

A **Bolt** is one build pass over a piece of the work that ends in something that runs.

## Heuristic used

The plan uses no scoring model. WSJF (Weighted Shortest Job First, which ranks work by value and urgency against size) would add nothing here, because:
- `unit-of-work-dependency.md` allows only one topological order, a chain from u1 to u6.
- Each epic's tests need data from the epic before it (Deferred Test Dependencies in `stories.md`).
- `team.md` builds Units one by one with no walking skeleton.

The order follows the dependency DAG (the map of which Unit needs which) exactly, with no deviation.

## Where the risk is handled

Risk is handled inside each Bolt, not by reordering. Each Bolt writes its P0 tests from `qa-checkpoints.md` first:

| Risk | Handled in | How |
|---|---|---|
| Wrong Dhaka cutoff for the deadline or expiry | Bolt 1, used in Bolts 2 and 6 | One `deadline_cutoff_utc` in `core/time.py`, with `now` passed in explicitly; boundary tests at 17:59:59 and 18:00:00 UTC |
| Opening limit broken under simultaneous actions | Bolt 6 (job lock from Bolt 1) | Job row lock, then the counts; concurrency tests; no double counting of hired applicants |
| Interview clashes across jobs | Bolt 5 | Database exclusion constraints and concurrency tests |
| Stale or simultaneous moves | Bolt 4 | `version` check returning 409; deadlock or timeout answering 409 `try_again` |
| Fake CV files | Bolt 3 | Content checks with pypdf and python-docx |
| Circular imports | Bolt 1, re-run in every Bolt | Import-cycle test, including the seed command |

## Value

Every Bolt ends with a working demo on `main` (see `bolt-plan.md`). The assignment counts only the last commit, so the order also makes sure the release check runs last, in Bolt 6.

## Sources

The order comes from `requirements.md`, `components.md`, `unit-of-work.md`, `unit-of-work-story-map.md`, `contract-summary.md` and `team-practices.md`.
