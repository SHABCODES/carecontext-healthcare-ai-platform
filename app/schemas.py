from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import ConsentScope


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=4, max_length=120)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class CurrentUserRead(BaseModel):
    username: str
    role: str


class PatientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    date_of_birth: date
    nhs_number: str | None = Field(default=None, max_length=32)


class PatientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    date_of_birth: date
    nhs_number: str | None
    created_at: datetime


class EncounterCreate(BaseModel):
    clinician_id: str = Field(min_length=2, max_length=80)
    note: str = Field(min_length=5)


class EncounterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    clinician_id: str
    note: str
    created_at: datetime


class ConsentCreate(BaseModel):
    scope: ConsentScope
    granted: bool
    lawful_basis: str = Field(min_length=3, max_length=80)


class ConsentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    scope: ConsentScope
    granted: bool
    lawful_basis: str
    recorded_at: datetime


class SummaryRequest(BaseModel):
    clinician_id: str = Field(min_length=2, max_length=80)
    reason: str = Field(min_length=3, max_length=120)


class SummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    clinician_id: str
    reason: str
    summary: str
    llm_provider: str
    redaction_count: int
    created_at: datetime


class AuditRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: str
    action: str
    patient_id: int | None
    purpose: str
    metadata_json: str
    created_at: datetime
