from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException

from app.auth import (
    AuthenticatedUser,
    UserRole,
    authenticate_user,
    create_access_token,
    get_current_user,
    require_roles,
)
from app.config import get_settings


class Credentials:
    def __init__(self, token: str) -> None:
        self.credentials = token


def test_authenticate_demo_clinician() -> None:
    user = authenticate_user("clinician@example.com", "clinician-demo")

    assert user is not None
    assert user.role == UserRole.CLINICIAN


def test_rejects_wrong_password() -> None:
    assert authenticate_user("clinician@example.com", "wrong-password") is None


def test_create_and_decode_access_token() -> None:
    token = create_access_token(
        AuthenticatedUser(username="clinician@example.com", role=UserRole.CLINICIAN)
    )

    user = get_current_user(Credentials(token))  # type: ignore[arg-type]

    assert user.username == "clinician@example.com"
    assert user.role == UserRole.CLINICIAN


def test_rejects_expired_token() -> None:
    settings = get_settings()
    expired = jwt.encode(
        {
            "sub": "clinician@example.com",
            "role": "clinician",
            "exp": datetime.now(UTC) - timedelta(seconds=1),
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(Credentials(expired))  # type: ignore[arg-type]

    assert exc.value.status_code == 401


def test_role_dependency_blocks_wrong_role() -> None:
    dependency = require_roles(UserRole.ADMIN)
    user = AuthenticatedUser(username="clinician@example.com", role=UserRole.CLINICIAN)

    with pytest.raises(HTTPException) as exc:
        dependency(user)

    assert exc.value.status_code == 403
