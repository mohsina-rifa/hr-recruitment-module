# NFR Requirements Questions — u4-pipeline-screen

BMAD agent: Architect (Winston)

No open questions. Every quality target U4 touches is already set by one of these sources:
- `requirements.md` (NFR1–NFR14);
- the approved SRS v1.1;
- the U1–U3 NFR records;
- U4's `functional-design-questions.md` (Q1–Q5, all A).

The targets they settle:
- recruiter-only access with 401, 403 and 404 (NFR5, FR7.3);
- CSRF on every write (NFR5);
- the job → application lock order with a 5 s lock timeout (NFR7);
- page size at most 100 (NFR8);
- UTC stored and Dhaka shown (NFR2);
- reasons of 1–500 characters, NFC-normalised (NFR14, NFR4);
- no personal data in logs (NFR6);
- loading, empty and error states, keyboard use and phone width (NFR11);
- no performance benchmark (NFR9, withdrawn).
