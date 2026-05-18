from datetime import UTC, datetime, timedelta
from enum import StrEnum
from hmac import compare_digest
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.config import get_settings


class UserRole(StrEnum):
    CLINICIAN = "clinician"
    ADMIN = "admin"


class AuthenticatedUser(BaseModel):
    username: str
    role: UserRole


security = HTTPBearer()

DEMO_USERS = {
    "clinician@example.com": {
        "password": "clinician-demo",
        "role": UserRole.CLINICIAN,
    },
    "admin@example.com": {
        "password": "admin-demo",
        "role": UserRole.ADMIN,
    },
}


def authenticate_user(username: str, password: str) -> AuthenticatedUser | None:
    user = DEMO_USERS.get(username)
    if user is None or not compare_digest(password, user["password"]):
        return None
    return AuthenticatedUser(username=username, role=user["role"])


def create_access_token(user: AuthenticatedUser) -> str:
    settings = get_settings()
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": user.username,
        "role": user.role,
        "exp": expires_at,
        "iat": datetime.now(UTC),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
) -> AuthenticatedUser:
    settings = get_settings()
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
        ) from exc

    username = payload.get("sub")
    role = payload.get("role")
    if not isinstance(username, str) or role not in set(UserRole):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims.",
        )
    return AuthenticatedUser(username=username, role=UserRole(role))


def require_roles(*allowed_roles: UserRole):
    def dependency(user: Annotated[AuthenticatedUser, Depends(get_current_user)]) -> AuthenticatedUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User role is not allowed to perform this action.",
            )
        return user

    return dependency

