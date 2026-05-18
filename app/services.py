import json

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, repositories, schemas
from app.llm import LlmProvider
from app.security import redact_direct_identifiers


def create_patient(db: Session, payload: schemas.PatientCreate) -> models.Patient:
    patient = models.Patient(**payload.model_dump())
    db.add(patient)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A patient with this NHS number already exists.",
        ) from exc
    db.refresh(patient)
    return patient


def add_consent(
    db: Session, patient_id: int, payload: schemas.ConsentCreate
) -> models.Consent:
    ensure_patient(db, patient_id)
    consent = models.Consent(patient_id=patient_id, **payload.model_dump())
    db.add(consent)
    db.commit()
    db.refresh(consent)
    return consent


def add_encounter(
    db: Session, patient_id: int, payload: schemas.EncounterCreate
) -> models.Encounter:
    ensure_patient(db, patient_id)
    encounter = models.Encounter(patient_id=patient_id, **payload.model_dump())
    db.add(encounter)
    append_audit_event(
        db,
        actor_id=payload.clinician_id,
        action="encounter.created",
        patient_id=patient_id,
        purpose="care_documentation",
        metadata={"encounter_id": "pending"},
    )
    db.commit()
    db.refresh(encounter)
    return encounter


def create_context_summary(
    db: Session,
    patient_id: int,
    payload: schemas.SummaryRequest,
    llm_provider: LlmProvider,
) -> models.ContextSummary:
    ensure_patient(db, patient_id)
    consent = repositories.latest_consent(
        db, patient_id, models.ConsentScope.LLM_CONTEXT_SUMMARY
    )
    if consent is None or not consent.granted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Patient has not granted consent for LLM context summaries.",
        )

    encounters = repositories.recent_encounters(db, patient_id)
    if not encounters:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No encounters available to summarize.",
        )

    redacted_notes = []
    total_redactions = 0
    for encounter in encounters:
        result = redact_direct_identifiers(encounter.note)
        redacted_notes.append(result.text)
        total_redactions += result.count

    summary_text = llm_provider.summarize_clinical_context(redacted_notes)
    summary = models.ContextSummary(
        patient_id=patient_id,
        clinician_id=payload.clinician_id,
        reason=payload.reason,
        summary=summary_text,
        llm_provider=llm_provider.name,
        redaction_count=total_redactions,
    )
    db.add(summary)
    append_audit_event(
        db,
        actor_id=payload.clinician_id,
        action="summary.generated",
        patient_id=patient_id,
        purpose=payload.reason,
        metadata={
            "llm_provider": llm_provider.name,
            "redaction_count": total_redactions,
            "encounter_count": len(encounters),
        },
    )
    db.commit()
    db.refresh(summary)
    return summary


def append_audit_event(
    db: Session,
    actor_id: str,
    action: str,
    patient_id: int | None,
    purpose: str,
    metadata: dict[str, object],
) -> models.AuditEvent:
    event = models.AuditEvent(
        actor_id=actor_id,
        action=action,
        patient_id=patient_id,
        purpose=purpose,
        metadata_json=json.dumps(metadata, sort_keys=True),
    )
    db.add(event)
    return event


def ensure_patient(db: Session, patient_id: int) -> models.Patient:
    patient = repositories.get_patient(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found.")
    return patient
