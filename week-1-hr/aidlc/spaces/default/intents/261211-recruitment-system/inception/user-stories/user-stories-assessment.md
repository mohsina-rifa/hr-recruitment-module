# User Stories Assessment

BMAD agent: PO (Sarah)

**Decision:** Execute

**Rationale:** the system is user-facing for three distinct personas (job seeker, recruiter, interviewer), carries complex business rules (Dhaka-time deadlines, an ordered pipeline with guarded moves, clash-free interviews, an opening limit across offers and hires), and the assignment requires user stories with acceptance criteria and QA checkpoints as deliverables.

**Factors considered:**
- Project type: greenfield web application with a REST API and pages.
- User-facing scope: public job pages, one recruiter screen, an interviewer view.
- Complexity signals: concurrency rules (duplicates, clashes, offer limit, simultaneous moves), time-zone boundaries, automatic side effects (offer withdrawal, interview cancellation).
- The team practice names every acceptance criterion as a test, so stories with numbered criteria drive the scenario-first testing directly.

**Where stories add most value:** Epic 4 (applicant pipeline) and Epic 6 (offer letters), the two hardest epics, as the PRD and the person directed; then Epic 5 (interview clashes) and the deadline boundary in Epic 2.
