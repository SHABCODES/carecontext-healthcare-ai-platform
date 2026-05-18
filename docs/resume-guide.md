# Resume and Interview Guide

## Project title

CareContext - full-stack GDPR-aware clinical context platform with LLM integration

## One-line resume description

Built a full-stack healthcare platform with a clinician dashboard and Python/FastAPI backend that generates LLM-assisted clinical context summaries with JWT role-based access control, patient consent checks, PHI redaction, PostgreSQL/Alembic persistence, Docker deployment, and audit logging for GDPR accountability.

## Strong resume bullets

- Designed a FastAPI backend for clinical context workflows, modeling patients, encounters, consent records, LLM-generated summaries, and audit events in SQLAlchemy/PostgreSQL.
- Built a browser-based clinician dashboard for login, patient creation, consent capture, encounter documentation, summary generation, and admin audit review.
- Implemented a GDPR-aware processing pipeline that blocks LLM summarization without explicit consent and redacts direct identifiers before data leaves the service boundary.
- Added JWT bearer authentication and role-based authorization to separate clinician workflows from admin-only audit log access.
- Introduced Alembic migrations to manage database schema changes in a production-style PostgreSQL workflow.
- Created an LLM provider abstraction to support frontier model integrations while keeping vendor-specific privacy controls isolated from domain logic.
- Added Docker Compose, typed Pydantic schemas, service/repository layering, and pytest coverage for consent enforcement, redaction, and audit behavior.

## Interview talking points

- **Motivation:** explain that the project is about the system around healthcare LLMs, not just making a model call.
- **Architecture:** explain why API, service, repository, redaction, and LLM provider layers are separated.
- **GDPR:** discuss consent, data minimization, auditability, retention metadata, and vendor data-processing agreements.
- **Access control:** explain why clinical endpoints require clinician/admin roles and audit events require admin access.
- **LLM safety:** explain why raw identifiers are redacted before provider calls and why prompts are not stored by default.
- **Scaling:** mention adding background jobs for long-running summaries, Postgres indexes, structured logs, tracing, and rate limiting.
- **Production hardening:** mention authentication, RBAC, migrations, secret management, regional data residency, and model evaluation.

## Suggested next enhancements

- Add OpenAI and Claude provider implementations behind the existing `LlmProvider` interface.
- Add async summary jobs with Redis/RQ or Celery.
- Add OpenTelemetry traces and structured JSON logs.
- Add patient search, summary history, and retention/deletion workflows for data subject requests.
