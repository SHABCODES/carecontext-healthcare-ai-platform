from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models


def get_patient(db: Session, patient_id: int) -> models.Patient | None:
    return db.get(models.Patient, patient_id)


def list_patients(db: Session) -> list[models.Patient]:
    return list(db.scalars(select(models.Patient).order_by(models.Patient.id.desc())).all())


def latest_consent(
    db: Session, patient_id: int, scope: models.ConsentScope
) -> models.Consent | None:
    statement = (
        select(models.Consent)
        .where(models.Consent.patient_id == patient_id, models.Consent.scope == scope)
        .order_by(models.Consent.recorded_at.desc(), models.Consent.id.desc())
        .limit(1)
    )
    return db.scalars(statement).first()


def recent_encounters(db: Session, patient_id: int, limit: int = 5) -> list[models.Encounter]:
    statement = (
        select(models.Encounter)
        .where(models.Encounter.patient_id == patient_id)
        .order_by(models.Encounter.created_at.desc(), models.Encounter.id.desc())
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def list_audit_events(db: Session, patient_id: int | None = None) -> list[models.AuditEvent]:
    statement = select(models.AuditEvent).order_by(models.AuditEvent.created_at.desc())
    if patient_id is not None:
        statement = statement.where(models.AuditEvent.patient_id == patient_id)
    return list(db.scalars(statement.limit(100)).all())

