# CareContext

CareContext is a full-stack portfolio project for regulated healthcare workflows using Python, FastAPI, PostgreSQL, Docker, and LLM integrations.

The project explores a practical healthtech problem: how to use LLMs in clinical workflows while still making consent, data minimization, access control, and auditability first-class parts of the backend.

Clinicians can log in, create a patient, record consent, add encounter notes, and generate a clinical context summary. Before the summary is generated, the backend checks consent and redacts direct identifiers from the text sent to the LLM provider boundary.

For more detail on the thinking behind the project, see [PROJECT_NOTES.md](PROJECT_NOTES.md).

## Why I Built It

I built this to practice the kind of backend engineering that matters in healthcare AI: not just calling an LLM, but designing the surrounding system so clinical data is handled deliberately.

The project is intentionally small enough to understand quickly, but it includes the production signals I would expect in a serious backend: typed schemas, service boundaries, migrations, auth, tests, Docker, and an audit trail.

## What It Does

- Create patients and encounter notes.
- Use a dashboard page for the full clinician workflow.
- Store and verify patient consent before processing.
- Generate clinician summaries only when consent permits processing.
- Redact emails, phone numbers, national IDs, dates of birth, and obvious direct identifiers before sending text to an LLM provider.
- Persist summary metadata without storing raw LLM prompts.
- Append audit events for sensitive actions.
- Protect clinical endpoints with JWT bearer tokens and role checks.
- Expose health and audit endpoints for operational visibility.

## Demo Accounts

```text
Clinician: clinician@example.com / clinician-demo
Admin:     admin@example.com / admin-demo
```

## Tech stack

- Python 3.11+
- FastAPI
- Pydantic Settings
- SQLAlchemy 2.x
- Alembic
- JWT bearer auth
- HTML/CSS/JavaScript dashboard
- PostgreSQL
- Docker / Docker Compose
- Pytest

## Quick start

Local Python:

```bash
python -m pip install -e .[dev]
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Docker:

```bash
cp .env.example .env
docker compose up --build
```

The clinician dashboard will be available at `http://localhost:8000`.

OpenAPI docs:

```text
http://localhost:8000/docs
```

Dashboard:

```text
http://localhost:8000/
```

## Example workflow

You can run the same flow from the dashboard at `http://localhost:8000/`.

Get a clinician token:

```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"clinician@example.com\",\"password\":\"clinician-demo\"}"
```

Use the returned token in protected requests:

```bash
TOKEN="paste-access-token-here"
```

Create a patient:

```bash
curl -X POST http://localhost:8000/patients \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"full_name\":\"Amina Virtanen\",\"date_of_birth\":\"1984-03-21\",\"nhs_number\":\"9434765919\"}"
```

Record consent:

```bash
curl -X POST http://localhost:8000/patients/1/consents \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"scope\":\"llm_context_summary\",\"granted\":true,\"lawful_basis\":\"explicit_consent\"}"
```

Add an encounter:

```bash
curl -X POST http://localhost:8000/patients/1/encounters \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"clinician_id\":\"dr-42\",\"note\":\"Patient Amina Virtanen reports chest tightness. Email amina@example.com. Phone +358 40 123 4567.\"}"
```

Generate a summary:

```bash
curl -X POST http://localhost:8000/patients/1/context-summary \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"clinician_id\":\"dr-42\",\"reason\":\"pre_visit_review\"}"
```

Admin-only audit access:

```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"admin@example.com\",\"password\":\"admin-demo\"}"
```

## Database migrations

Run migrations against the configured database:

```bash
alembic upgrade head
```

Create a future migration after model changes:

```bash
alembic revision --autogenerate -m "describe change"
```

## Architecture

```mermaid
flowchart LR
    Client["Clinician dashboard"] --> API["FastAPI API"]
    API --> Consent["Consent service"]
    API --> Redaction["PHI redaction"]
    API --> LLM["LLM provider abstraction"]
    API --> Audit["Audit service"]
    API --> DB[("PostgreSQL")]
    Consent --> DB
    Audit --> DB
    LLM --> Mock["Mock provider"]
    LLM -. production .-> Frontier["OpenAI / Claude"]
```

## Resume bullet

Built a full-stack GDPR-aware healthcare platform with a clinician dashboard and Python/FastAPI backend integrating JWT role-based access control, LLM-generated clinical context summaries, consent enforcement, PHI redaction, PostgreSQL/Alembic persistence, audit logging, Dockerized deployment, and automated tests.

## Known Limitations

- Demo users are stored in code. A production version should use a real identity provider or hashed users in the database.
- The LLM provider is mocked for repeatable local testing.
- Redaction is pattern-based and covers obvious identifiers, not every possible PHI case.
- Summary generation is synchronous. A production version should use background jobs for reliability and scale.
- This is not a certified medical device or production clinical system.

## Security and compliance notes

This is a portfolio project, not a certified medical device or production clinical system. The code demonstrates engineering practices relevant to regulated healthcare systems:

- Do not process notes without explicit consent for the requested scope.
- Require JWT bearer authentication for clinical endpoints and admin role access for audit logs.
- Redact direct identifiers before LLM processing.
- Log access and processing actions with actor, purpose, and patient reference.
- Keep raw clinical text in the database, but send only minimized text to the LLM boundary.
- Keep LLM provider code isolated so production deployments can enforce regional routing, zero-retention settings, and vendor DPAs.
