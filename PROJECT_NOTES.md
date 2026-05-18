# Project Notes

I built CareContext to explore a question that feels very relevant to modern healthtech: how can an LLM be useful in a clinical workflow without treating privacy, consent, and auditability as an afterthought?

The project is intentionally small, but I tried to make the backend decisions realistic. The core workflow is simple: a clinician logs in, creates a patient, records consent, adds an encounter note, and generates a context summary. Behind that flow, the API checks consent, redacts direct identifiers before the LLM boundary, stores the summary metadata, and writes audit events for sensitive actions.

## What I Focused On

I focused more on the backend shape than on building a large UI. The frontend is a lightweight dashboard so the workflow can be tested without needing Postman or Swagger, but the main engineering work is in the API boundaries, data model, auth, consent checks, redaction, and audit trail.

I also kept the LLM provider mocked. That makes the project easier to test and safer to share publicly. The provider is behind an interface, so a real OpenAI or Claude implementation can be added without changing the patient, consent, or audit logic.

## Tradeoffs

- **Demo users instead of a full identity provider:** JWT auth and role checks are implemented, but users are stored in code for demo purposes. In production I would use an identity provider or a properly hashed user table.
- **Simple PHI redaction:** The redaction layer handles obvious identifiers like emails, phone numbers, DOB-style text, and NHS-number patterns. A production system would need stronger detection, clinical validation, and probably a vendor or model-based de-identification step.
- **Synchronous summaries:** Summary generation happens during the request. For real workloads, I would move this to a background job queue and expose job status.
- **SQLite-friendly local setup:** The app runs locally with SQLite by default, while Docker Compose is configured for PostgreSQL. This keeps the demo easy to run, but Postgres should be the production target.
- **Minimal frontend:** The dashboard is deliberately simple. I wanted the UI to make the backend flow visible without turning this into a frontend-heavy project.

## What I Would Improve Next

- Add hashed user persistence and refresh tokens.
- Add a real LLM provider implementation with regional routing and zero-retention configuration where available.
- Add background jobs for summary generation.
- Add OpenTelemetry tracing and structured JSON logs.
- Add field-level audit metadata for more sensitive reads and writes.
- Add retention and deletion workflows for GDPR data subject requests.
- Expand the frontend with patient search and summary history.

## Interview Framing

The main thing I would emphasize in an interview is that LLM integration in healthcare is not just an API call. The important parts are the system boundaries around the model: consent, minimization, auditability, access control, vendor isolation, and a clear path to production hardening.

