# Scalability Requirements — u5-interviews

BMAD agent: Architect (Winston)

Derived from `requirements.md` (NFR1–NFR14), U5's `functional-spec.md` and `rules.md`, `contract-summary.md` (C1, C7, C9) and the approved SRS v1.1. Only what U5 adds is listed.

| ID | Requirement | Verified by |
|---|---|---|
| NFR7.13 | Two clashing bookings at the same moment give exactly one success and one 409. The database constraint decides, not a check in Python. | AC5.2.6, a test with real threads |
| NFR7.14 | Schedule, reschedule and cancel lock the application row, then the interview row. Complete locks only the interview row. This follows the C9 order (job → application → interview). Interviews take no job lock, because no interview rule reads the job or its counts. It is the same order the pipeline uses when it cancels interviews, so a move and a reschedule never deadlock. A lock wait over 5 s answers 409 `try_again` and changes nothing, reusing U1's lock helper. | A test where a move and a reschedule run at the same moment; a test that holds the application row lock from a second connection for more than 5 s and expects `try_again` |
| NFR8.7 | Both interview lists are paged: 20 by default, at most 100, with the total count. A `page_size` outside 1–100 answers 422 `page_size`. A page past the end falls back to page 1, using the shared `paginate_or_first` from U4. | AC5.1.6, AC5.1.7, AC5.5.10, AC5.5.11; plus tests for `page_size=0` and a page past the end |

Note added during Code Generation: schedule and reschedule also take transaction-level advisory locks on the interviewer and the applicant key, in sorted order after the application lock. Without them, two clashing INSERTs into the exclusion constraint could deadlock, and the loser would get `try_again` instead of the clash code (AC5.2.6).
