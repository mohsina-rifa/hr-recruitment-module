# Functional Design Questions — u3-apply

BMAD agent: Architect (Winston)

Settled already (no question): the fields (full name, email, CV; no phone), the limits (NFR14), one application per job and email after trimming and lower-casing (FR3.2), real PDF or DOCX by content, 1 byte to 5 MB (FR3.3, FR3.4), salary and type snapshot (FR3.6), step Applied (FR3.7), CSRF on apply, a closed job answers 409 `conflict` and a draft or missing job 404, private CV storage under generated names (NFR5), and no file left behind for a refused application (AC3.2.6).

## Q1. Applying without JavaScript

The public job pages already work without JavaScript (AC2.1.8). How should the apply form behave?

A. Progressive: a normal form that posts and works without JavaScript; with JavaScript on, the browser checks type and size first and sends it without a page reload (AC3.4.1, AC3.4.2, AC3.4.7)
B. JavaScript only: the form needs JavaScript; without it a message says to turn it on
X. Other (please specify)

[Answer]: A

## Q2. Email comparison

Staff emails are compared after Unicode NFC, trimming and lower-casing. Should applicant emails use the same rule for the one-application check?

A. Yes, the same rule (NFC, trim, lower case) and the same shared helper
B. Only trim and lower case, as FR3.2 states, without NFC
X. Other (please specify)

[Answer]: A

## Q3. The CV's original file name

The file is stored under a generated name. What happens to the name the job seeker's file had?

A. Keep a cleaned copy of the original name (path parts and control characters removed, at most 150 characters) as information only, for the recruiter's download in U4
B. Keep nothing; the download in U4 uses a name built from the applicant and job
X. Other (please specify)

[Answer]: A

## Q4. Password-protected or damaged PDFs

A PDF can be real but encrypted with a password, or start correctly and be cut off. Which PDFs count as real?

A. A PDF counts when the PDF reader opens it and finds at least one page; an encrypted PDF that opens without a password counts, one that needs a password is refused with 422 naming `cv`
B. Any file the PDF reader opens counts, even one that needs a password to read
X. Other (please specify)

[Answer]: A

## Q5. After a successful application

AC3.4.6 says a confirmation is shown on the job page. What happens to the form?

A. The confirmation replaces the form; reloading the page shows the form again, and a second try answers 409 with the already-applied message
B. The confirmation shows above the form, which is emptied and stays
X. Other (please specify)

[Answer]: A
