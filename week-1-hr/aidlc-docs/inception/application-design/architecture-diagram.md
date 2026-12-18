# Architecture Diagram — Acme Digital Recruitment System

BMAD agent: Architect (Winston)

Source: `aidlc-docs/inception/requirements/srs.md` (SRS v1.0). Kept in step with the SRS; the SRS is the reference if they ever differ.

## System Context and Containers

```mermaid
flowchart LR
  subgraph Users
    JS[Job seeker<br/>no account]
    RC[Recruiter]
    IV[Interviewer]
  end
  subgraph Browser["Browser"]
    PUB[Public job pages<br/>list, detail, apply]
    REC[Recruiter screen<br/>pipeline, jobs, interviews, offers]
    MYI[My interviews]
    ALP[Alpine.js behaviours]
  end
  subgraph App["Django application (monolith)"]
    TPL[Django Templates<br/>page views]
    API[DRF REST API /api/<br/>every write]
    AUTH[Session sign-in<br/>and role checks]
    SVC[Service layer<br/>business rules]
    AUD[Audit trail]
  end
  DB[(PostgreSQL<br/>constraints, locks, transactions)]
  FS[[CV file storage<br/>outside web root]]
  JS --> PUB
  RC --> REC
  IV --> MYI
  PUB & REC & MYI -- HTML pages --> TPL
  ALP -- JSON over HTTP --> API
  TPL --> AUTH
  API --> AUTH
  AUTH --> SVC
  SVC --> AUD
  SVC --> DB
  AUD --> DB
  SVC --> FS
```

Text fallback: job seekers use the public job pages; recruiters use the recruiter screen; interviewers use "My interviews". Django renders these pages from templates; Alpine.js on the pages sends every write to the DRF REST API over JSON/HTTP. Both the page views and the API check the session sign-in and roles and call one service layer, which applies the business rules, writes the audit trail, and stores data in PostgreSQL and CV files on local disk outside the web root. This diagram is copied to `aidlc-docs/inception/application-design/` with the ERD.

## Components inside the Django App

```mermaid
graph LR
  JSC[static/js Alpine components] -- JSON /api/v1 --> VIEWS
  subgraph DjangoApp["app/ (Django)"]
    VIEWS[Views: pages and DRF] --> ACC[accounts]
    VIEWS --> JOBS[jobs]
    VIEWS --> APPS[applications]
    VIEWS --> INT[interviews]
    VIEWS --> OFF[offers]
    REC[recruiter pages] --> JOBS & APPS & INT & OFF
    APPS --> JOBS
    APPS --> INT
    APPS --> OFF
    INT --> APPS
    OFF --> JOBS
    JOBS & APPS & INT & OFF --> AUD[audit]
    JOBS & APPS & INT & OFF --> CORE[core]
  end
  JOBS & APPS & INT & OFF & AUD --> DB[(PostgreSQL)]
  APPS --> FS[[Private CV storage]]
```

Text fallback: the Alpine components call the DRF views over JSON. Views call the business-area services: accounts, jobs, applications, interviews, offers; the recruiter pages read from jobs, applications, interviews and offers. Applications calls jobs (is it open), interviews (cancel, completed check) and offers (withdraw, accepted check); interviews checks the application's step; offers locks the job row for the opening limit. All business areas write to audit and use core, store data in PostgreSQL, and applications stores CVs in private storage.
