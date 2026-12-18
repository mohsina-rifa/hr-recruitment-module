# Entities — u6-offers

BMAD agent: Architect (Winston)

U6 adds three stored entities, all owned by Offers: `Clause`, `Offer` and `OfferClause`. It reads:
- U2's `Job`: `salary_min`, `salary_max`, `employment_type`, `openings` and its status;
- U3's `Application`: `step` and its snapshot;
- U1's `User`.

It writes `AuditEntry` (U1) for every create, expiry change, send, response and withdrawal.

Sources:
- `unit-of-work.md` (U6);
- `stories.md`: US6.1–US6.10, plus AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6 carried here;
- `requirements.md`: FR4.5, FR4.6, FR4.10, FR6.1–FR6.8, NFR2, NFR4, NFR7, NFR8, NFR11;
- `components.md`: Offers, Applications, Jobs, RecruiterScreen;
- `contract-summary.md`: C5 and C8;
- the SRS Offer, Clause and OfferClause tables;
- the answers in `functional-design-questions.md` (all A).

```yaml
entities:
  - name: Clause
    owner: Offers
    description: "One clause of the seeded catalogue. Its group is the only condition (FR6.1)."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: group, type: enum, required: true, allowed: [common, permanent, contract]}
      - {name: title, type: string, required: true, max: 200, constraints: "Bangla or English"}
      - {name: body, type: text, required: true, constraints: "Bangla or English"}
      - {name: position, type: integer, required: true, constraints: "print order inside the catalogue"}
    entity_constraints:
      - "seeded only; no endpoint creates, edits or deletes a clause"
      - "never deleted while an OfferClause references it"
    relationships:
      - {to: OfferClause, cardinality: "one-to-many", direction: "a Clause is copied into many OfferClauses"}
  - name: Offer
    owner: Offers
    description: "One offer letter for an application at step Offer."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: application, type: reference, required: true, references: Application, constraints: "at step offer when created"}
      - {name: salary, type: integer, required: true, min: 0, constraints: "BDT; entered by the recruiter at creation, inside the job's current salary_min..salary_max (Q5 A); never changed afterwards (Q2 A)"}
      - {name: employment_type, type: enum, required: true, allowed: [permanent, contract], constraints: "the job's current type at creation; never changed afterwards"}
      - {name: snapshot_differs, type: boolean, required: true, constraints: "true when the job's current salary range or type differs from the application's snapshot at creation (FR6.3)"}
      - {name: status, type: enum, required: true, allowed: [draft, sent, accepted, declined, expired, withdrawn], default: draft}
      - {name: expires_on, type: date, required: false, constraints: "Dhaka calendar date; optional while Draft, required to send, not before today in Dhaka when sent (Q3 A); changeable only while Draft"}
      - {name: sent_at, type: datetime, required: false, constraints: "UTC; set when sent"}
      - {name: responded_at, type: datetime, required: false, constraints: "UTC; set when Accepted or Declined is recorded"}
      - {name: withdrawn_at, type: datetime, required: false, constraints: "UTC; set when withdrawn"}
      - {name: created_by, type: reference, required: true, references: User, constraints: "the recruiter who created it (SRS Offer table)"}
      - {name: created_at, type: datetime, required: true, constraints: "UTC"}
    entity_constraints:
      - "one_open_offer: at most one offer per application whose status is draft, sent or accepted (FR6.7)"
      - "salary >= 0"
      - "status sent, accepted and declined require expires_on and sent_at"
      - "declined, expired and withdrawn are final; accepted changes only to withdrawn"
      - "a Sent offer reads as expired from deadline_cutoff_utc(expires_on), checked on every read, before it is stored as expired (FR6.5)"
      - "never deleted"
    relationships:
      - {to: Application, cardinality: "many-to-one", direction: "an Application has many Offers over time, at most one open"}
      - {to: OfferClause, cardinality: "one-to-many", direction: "an Offer owns its copied clauses"}
      - {to: User, cardinality: "many-to-one", direction: "created_by"}
  - name: OfferClause
    owner: Offers
    description: "The clause text as copied into one offer when it was created, so later catalogue edits never change a letter (AC6.1.5)."
    attributes:
      - {name: id, type: integer, required: true, unique: true}
      - {name: offer, type: reference, required: true, references: Offer}
      - {name: clause, type: reference, required: true, references: Clause}
      - {name: title, type: string, required: true, max: 200}
      - {name: body, type: text, required: true}
      - {name: position, type: integer, required: true, constraints: "common clauses first, then the employment type's clauses, each group in catalogue position order"}
    entity_constraints:
      - "written only when the offer is created; never changed"
    relationships:
      - {to: Offer, cardinality: "many-to-one", direction: "belongs to one Offer"}
      - {to: Clause, cardinality: "many-to-one", direction: "copied from one Clause"}
  - name: OfferRequest
    owner: Offers
    description: "Derived view, never stored: what the recruiter sends to create an offer."
    attributes:
      - {name: salary, type: integer, required: true}
      - {name: expires_on, type: date, required: false}
  - name: ResponseRequest
    owner: Offers
    description: "Derived view, never stored: the candidate's recorded answer."
    attributes:
      - {name: response, type: enum, required: true, allowed: [accepted, declined]}
  - name: WithdrawRequest
    owner: Offers
    description: "Derived view, never stored: a direct withdrawal."
    attributes:
      - {name: reason, type: string, required: true, max: 500, constraints: "NFC-normalised and trimmed; not blank (Q4 A)"}
```

## Summary

- **Clause** is the seeded catalogue, in three groups.
- **Offer** holds the recruiter-entered salary, the job's type, the snapshot warning flag, the state and the expiry date.
- **OfferClause** freezes the letter's clause text when the offer is created.
- Three request views describe create, response and withdraw.
- The database enforces one open offer per application (`one_open_offer`).
- The opening limit spans several rows, so the service enforces it under the job row lock.
