# NFR Requirements Questions — u5-interviews

BMAD agent: Architect (Winston)

There are no open questions. Every quality target U5 touches is already set by one of these sources:
- `requirements.md` (NFR1–NFR14);
- the approved SRS v1.1;
- the U1–U4 NFR records;
- U5's `functional-design-questions.md` (Q1–Q5, all A).

The targets they settle:
- **Access:** recruiter and interviewer roles with 401, 403 and 404 (NFR5, FR7.3), and CSRF on every write.
- **Locking and clashes:** the lock order job → application → interview, with a 5 s lock timeout (NFR7); the database exclusion constraints as the final clash judge.
- **Time:** Dhaka input and UTC storage (NFR2); Friday and Saturday as the weekend (NFR3).
- **Input limits:** cancel reason at most 500 characters and completion note at most 1,000 (NFR14).
- **Lists, screens and logs:** paging of 20 by default and 100 at most (NFR8); loading, empty and error states, phone width and keyboard use (NFR11); JSON logs with no personal data (NFR6).
