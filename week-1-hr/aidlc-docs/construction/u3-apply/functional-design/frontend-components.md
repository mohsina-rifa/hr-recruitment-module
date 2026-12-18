# Frontend Components — u3-apply

BMAD agent: Architect (Winston)

The apply form lives in the slot U2 left on the public job page. It is server-rendered and works without JavaScript; a small script adds the browser checks and sending without reload (BR5.3).

## Hierarchy

- Job page (U2)
  - ApplyForm (shown only when the job is open)
    - ErrorSummary (shown on errors; links to each field in error)
    - Field: Full name (text, required, maxlength 150)
    - Field: Email (email, required, maxlength 254)
    - Field: CV (file, required, accept `.pdf,.docx`)
    - SubmitButton ("Apply"; "Sending…" and disabled while sending)
  - ApplyConfirmation (replaces ApplyForm after 201)

## State (with JavaScript)

| State | Shown |
|---|---|
| idle | the form |
| checking | browser file check; on failure the message beside CV, nothing sent |
| sending | button shows the sending state and is disabled |
| error | answers kept, messages beside fields, ErrorSummary, focus on the first field in error |
| done | ApplyConfirmation |

## Messages

| Case | Field | Message |
|---|---|---|
| file over 5 MB (browser or server) | CV | "Your CV must be 5 MB or smaller." |
| not PDF or DOCX (browser or server) | CV | "Please choose a PDF or DOCX file." |
| empty file | CV | "Your CV file is empty." |
| name missing or too long | Full name | "Enter your full name (up to 150 characters)." |
| email not valid or too long | Email | "Enter a valid email address." |
| 409 duplicate | form | "You have already applied for this job." |
| 409 job not open | form | "This job is no longer taking applications." |
| 201 | — | "Thank you. Your application has been received." |

## Accessibility

Real labels on every field; each message linked to its field with `aria-describedby` and the field marked `aria-invalid`; focus moves to the first field in error (or the summary when the error is not a field); status shown in words, never colour alone; usable at 360 px and by keyboard (NFR11).

## API integration

`POST /api/v1/public/jobs/{id}/applications` (multipart, `X-CSRFToken` header) with JavaScript; the job page's apply address as a normal form post without it. Both run the same service (W1).
