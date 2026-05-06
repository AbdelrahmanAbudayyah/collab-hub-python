from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import ConflictException, UnauthorizedException
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.schemas.auth import AuthResponse, RegisterRequest, TokenUser
from app.services.jwt_service import (
    create_access_token,
    create_refresh_token,
    hash_token,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def _verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def _build_auth_response(user: User, access_token: str) -> AuthResponse:
    return AuthResponse(
        access_token=access_token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=TokenUser.model_validate(user),
    )


async def register(session: AsyncSession, data: RegisterRequest) -> tuple[AuthResponse, str]:
    existing = (await session.execute(select(User).where(User.email == data.email))).scalar_one_or_none()
    if existing:
        raise ConflictException("Email already in use")

    user = User(
        email=data.email,
        password_hash=_hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
    )
    session.add(user)
    await session.flush()

    raw_refresh = create_refresh_token()
    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_refresh),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
    )
    session.add(refresh_token)
    await session.commit()
    await session.refresh(user)

    return _build_auth_response(user, create_access_token(str(user.id))), raw_refresh


async def login(session: AsyncSession, email: str, password: str) -> tuple[AuthResponse, str]:
    user = (await session.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if not user or not _verify_password(password, user.password_hash):
        raise UnauthorizedException("Invalid email or password")

    raw_refresh = create_refresh_token()
    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_refresh),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
    )
    session.add(refresh_token)
    await session.commit()

    return _build_auth_response(user, create_access_token(str(user.id))), raw_refresh


async def refresh(session: AsyncSession, raw_refresh: str) -> tuple[AuthResponse, str]:
    token_hash = hash_token(raw_refresh)
    record = (
        await session.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked == False,
            )
        )
    ).scalar_one_or_none()

    if not record or datetime.now(timezone.utc) > record.expires_at.replace(tzinfo=timezone.utc):
        raise UnauthorizedException("Invalid or expired refresh token")

    record.revoked = True

    user = await session.get(User, record.user_id)
    new_raw = create_refresh_token()
    new_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(new_raw),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
    )
    session.add(new_record)
    await session.commit()

    return _build_auth_response(user, create_access_token(str(user.id))), new_raw


async def logout(session: AsyncSession, raw_refresh: str) -> None:
    token_hash = hash_token(raw_refresh)
    record = (
        await session.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
    ).scalar_one_or_none()
    if record:
        record.revoked = True
        await session.commit()