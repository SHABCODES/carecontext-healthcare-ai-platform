from collections.abc import Generator

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, schemas, services
from app.database import Base
from app.llm import MockLlmProvider


@pytest.fixture()
def db() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


def test_summary_requires_consent(db: Session) -> None:
    patient = services.create_patient(
        db,
        schemas.PatientCreate(
            full_name="Amina Virtanen",
            date_of_birth="1984-03-21",
            nhs_number="9434765919",
        ),
    )
    services.add_encounter(
        db,
        patient.id,
        schemas.EncounterCreate(
            clinician_id="dr-42",
            note="Patient reports chest tightness. Email amina@example.com.",
        ),
    )

    with pytest.raises(HTTPException) as exc:
        services.create_context_summary(
            db,
            patient.id,
            schemas.SummaryRequest(clinician_id="dr-42", reason="pre_visit_review"),
            MockLlmProvider(),
        )

    assert exc.value.status_code == 403


def test_summary_redacts_note_and_writes_audit_event(db: Session) -> None:
    patient = services.create_patient(
        db,
        schemas.PatientCreate(
            full_name="Amina Virtanen",
            date_of_birth="1984-03-21",
            nhs_number="9434765919",
        ),
    )
    services.add_consent(
        db,
        patient.id,
        schemas.ConsentCreate(
            scope=models.ConsentScope.LLM_CONTEXT_SUMMARY,
            granted=True,
            lawful_basis="explicit_consent",
        ),
    )
    services.add_encounter(
        db,
        patient.id,
        schemas.EncounterCreate(
            clinician_id="dr-42",
            note="Patient reports chest tightness. Email amina@example.com.",
        ),
    )

    summary = services.create_context_summary(
        db,
        patient.id,
        schemas.SummaryRequest(clinician_id="dr-42", reason="pre_visit_review"),
        MockLlmProvider(),
    )

    audit_events = db.query(models.AuditEvent).all()
    assert summary.redaction_count == 1
    assert "amina@example.com" not in summary.summary
    assert any(event.action == "summary.generated" for event in audit_events)


def test_create_patient_returns_conflict_for_duplicate_nhs_number(db: Session) -> None:
    payload = schemas.PatientCreate(
        full_name="Amina Virtanen",
        date_of_birth="1984-03-21",
        nhs_number="9434765919",
    )
    services.create_patient(db, payload)

    with pytest.raises(HTTPException) as exc:
        services.create_patient(db, payload)

    assert exc.value.status_code == 409
