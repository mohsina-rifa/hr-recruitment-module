# Security Design: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `security-requirements.md` (S2.1 to S2.7), `logical-components.md`, `functional-spec.md` (sections 2 to 5, 8).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| S2.1 | Accounts permission layer (`require_role`) on the create and reassign routes | The role check runs before any input is read, so a salesperson gets 403 for good and bad input alike. The create link and form are rendered only when the signed-in role is MANAGER. |
| S2.2 | Lead queryset by role and `require_owner` on lead detail | A salesperson's list is filtered to leads they own; detail by another salesperson's lead returns 404. Order: 401, 403, 404. |
| S2.3 | Request serializers for create, reassign and list | Each field is validated on the server: `name` (non-blank, at most 200), `assignee` (an existing user with role SALESPERSON), `page`. A bad field gives 422 with `error.fields`; nothing is saved. |
| S2.4 | Log filter and request log (built in U1) | The request log holds method, path, status and time. Lead names and bodies are never logged. |
| S2.5 | Seed command | The sample leads are made-up names; the file holds no secret. |
| S2.6 | API error handler (built in U1) | Every refusal uses the one error body; an unexpected failure is a generic 500. |
| S2.7 | Framework CSRF protection | The screen's create and reassign posts carry the token; API session authentication checks it only for a signed-in request, as in U1. |

## Order of checks

1. Sign-in (401). 2. Role (403). 3. Existence and ownership (404). 4. Input fields (422). The reassign route locks the lead row after step 3 and before the owner checks (rules.md BR2.11): the current-owner check (BR2.9) and the salesperson check (BR2.4) run after the lock, on the owner as the lock sees it.

## Not designed in U2

- Rate limiting and per-field encryption: not in the SRS.
