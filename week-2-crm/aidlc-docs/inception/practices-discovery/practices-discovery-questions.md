# Practices Discovery Questions

> Answered by the person in the practices-discovery interview. Every answer is
> recorded in its `[Answer]` line. Q4 is superseded by the Request Changes
> revision (local execution only; see `evidence.md`).

## Question 1: Integration branch

Which branch should the team's work and AI-DLC records merge into? The working branch is `feature/week-2-crm`; the proposed integration branch is `main`.

A. main
B. feature/week-2-crm
X. Other (please specify)

[Answer]: B. feature/week-2-crm

## Question 2: Testing approach

Which testing approach should the team use? Test-after means writing tests once each layer is implemented; TDD means writing the failing test first.

A. Test-after (Recommended)
B. TDD (write the failing test first)
X. Other (please specify)

[Answer]: A. Test-after (Recommended)

## Question 3: Walking skeleton

Build a thin end-to-end slice first? A walking skeleton is a minimal version that runs the whole way through, built first to prove the pieces connect before the real features go in.

A. Yes, build a walking skeleton first
B. No, build features directly
X. Other (please specify)

[Answer]: B. No, build features directly

## Question 4: Deployment

Should deployment be a target now, or only recorded as intent? The default is to deploy on merge to a staging environment, with manual approval for production.

A. Record as intent only (Recommended)
B. Deployment target now
X. Other (please specify)

[Answer]: A. Record as intent only (Recommended). Superseded by the Request Changes revision: local execution only, no hosted deployment.
