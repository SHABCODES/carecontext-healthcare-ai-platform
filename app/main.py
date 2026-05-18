from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app import repositories, schemas, services
from app.auth import UserRole, authenticate_user, create_access_token, get_current_user, require_roles
from app.config import get_settings
from app.database import Base, engine, get_db
from app.llm import LlmProvider, get_llm_provider

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
def startup() -> None:
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(static_dir / "index.html")


@app.post("/auth/token", response_model=schemas.TokenResponse)
def login(payload: schemas.LoginRequest):
    user = authenticate_user(payload.username, payload.password)
    if user is None:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    return schemas.TokenResponse(
        access_token=create_access_token(user),
        expires_in=settings.access_token_expire_minutes * 60,
    )


@app.get("/auth/me", response_model=schemas.CurrentUserRead)
def read_current_user(user=Depends(get_current_user)):
    return schemas.CurrentUserRead(username=user.username, role=user.role)


@app.post("/patients", response_model=schemas.PatientRead, status_code=201)
def create_patient(
    payload: schemas.PatientCreate,
    db: Session = Depends(get_db),
    _user=Depends(require_roles(UserRole.CLINICIAN, UserRole.ADMIN)),
):
    return services.create_patient(db, payload)


@app.get("/patients", response_model=list[schemas.PatientRead])
def list_patients(
    db: Session = Depends(get_db),
    _user=Depends(require_roles(UserRole.CLINICIAN, UserRole.ADMIN)),
):
    return repositories.list_patients(db)


@app.post("/patients/{patient_id}/consents", response_model=schemas.ConsentRead, status_code=201)
def add_consent(
    patient_id: int,
    payload: schemas.ConsentCreate,
    db: Session = Depends(get_db),
    _user=Depends(require_roles(UserRole.CLINICIAN, UserRole.ADMIN)),
):
    return services.add_consent(db, patient_id, payload)


@app.post("/patients/{patient_id}/encounters", response_model=schemas.EncounterRead, status_code=201)
def add_encounter(
    patient_id: int,
    payload: schemas.EncounterCreate,
    db: Session = Depends(get_db),
    _user=Depends(require_roles(UserRole.CLINICIAN, UserRole.ADMIN)),
):
    return services.add_encounter(db, patient_id, payload)


@app.post("/patients/{patient_id}/context-summary", response_model=schemas.SummaryRead)
def create_context_summary(
    patient_id: int,
    payload: schemas.SummaryRequest,
    db: Session = Depends(get_db),
    llm_provider: LlmProvider = Depends(get_llm_provider),
    _user=Depends(require_roles(UserRole.CLINICIAN, UserRole.ADMIN)),
):
    return services.create_context_summary(db, patient_id, payload, llm_provider)


@app.get("/audit-events", response_model=list[schemas.AuditRead])
def list_audit_events(
    patient_id: int | None = None,
    db: Session = Depends(get_db),
    _user=Depends(require_roles(UserRole.ADMIN)),
):
    return repositories.list_audit_events(db, patient_id)
