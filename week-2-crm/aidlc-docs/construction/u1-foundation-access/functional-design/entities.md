# Entities: U1 Foundation and access

BMAD agent: Architect (Winston)
Sources: `components.md` (Accounts, domain_shared), `contract-summary.md` (C6, C9), `requirements.md` (A1, NFR2, NFR11).
Scope: U1 owns one entity, AppUser (component Accounts). domain_shared owns no entity.

## Source of truth

```yaml
entities:
  - name: AppUser
    owned_by: Accounts
    description: A person who signs in. Holds exactly one role.
    identifier: id
    attributes:
      - name: id
        logical_type: integer
        required: true
        unique: true
        note: Surrogate key.
      - name: email
        logical_type: text
        required: true
        unique: true
        constraints: non-empty after trimming; maximum 254 characters
      - name: password_hash
        logical_type: text
        required: true
        constraints: stores a salted one-way hash only; never the plain password
      - name: role
        logical_type: enum
        required: true
        allowed_values: [MANAGER, SALESPERSON]
        note: Exactly one role per user (A1).
      - name: full_name
        logical_type: text
        required: true
        constraints: non-empty after trimming; maximum 200 characters; Bangla or English, stored as entered
    entity_constraints:
      - Email is unique across all users.
      - Each user has exactly one role.
    relationships: []
```

## Human-readable summary

- **AppUser** is the only entity in U1. It is the actor for every later history event (actor_id, owned by Accounts).
- A session is held by the framework's session store and is not an entity of this design.
- The lead, follow-up and history entities belong to U2 and U3 and are not designed here.
