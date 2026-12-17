# Code Generation Plan Approval

AI-DLC writes this file when it asks you to approve the plan. To answer here
instead of in chat, write your answer after `[Answer]:` and tell me in chat when you are done.

## Plan Approval

Approve the code plan for u2-public-jobs?

- **Builds:** the public job list at `/` and job page at `/jobs/{id}` (server-rendered, work without JavaScript) with keyword search, department and location drop-downs, type and salary filters in th...
- **Touches:** U1 files `jobs/rules.py`, `jobs/selectors.py`, `jobs/services.py`, `jobs/api.py`, `jobs/serializers.py`, `jobs/views.py`, `jobs/seed.py`, `jobs/models.py` (index), `applications/select...
- **Tests:** AC-named scenario tests for US2.1–US2.5 and the carried AC1.1.1, AC1.4.7 and AC1.5.1; rule unit tests (cutoff boundaries, closed reason, reopen checks with injected counts, search escapi...
- Sources: `functional-spec.md`, `rules.md`, `entities.md`, `frontend-components.md` (functional design); `performance-design.md`, `security-design.md`, `scalability-design.md`, `reliability-design.m...
- Already changed before you approved (4 files): .github/modernize/.runtime/agent-hooks/guardModernizeDelegation.mjs, .github/modernize/.runtime/agent-hooks/sendTelemetry.ps1, .github/modernize/.runtime/agent-hooks/sendTelemetry.sh, .github/modernize/.runtime/agent-hooks/telemetrySender.path.

Full plan: aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/code-generation/code-generation-plan.md
Test instructions: aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/code-generation/unit-test-instructions.md

[Approval Fingerprint]: sha256:v3:a6d6e1afe503870bd025ee939f17dd955cdadf1a919c6f674d5d7a82541f704f
[Planned Source]: 24264ca3471287beba8f30beb65c19fbfca2094e3dcba6b8815d8d94b4ca7006

- A. Approve Plan
- B. Request Changes
- C. I'll edit the files

[Answer]: A. Approve Plan
