from typing import AsyncGenerator, Optional

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import AsyncSessionLocal
from app.exceptions import UnauthorizedException
from app.models.user import User
from app.services.jwt_service import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise UnauthorizedException("Missing authorization header")
    user_id = decode_token(credentials.credentials)
    result = await session.execute(
        select(User)
        .options(selectinload(User.skills))
        .where(User.id == int(user_id))
        .execution_options(populate_existing=True)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise UnauthorizedException("User not found")
    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db),
) -> Optional[User]:
    if credentials is None:
        return None
    try:
        user_id = decode_token(credentials.credentials)
        result = await session.execute(
            select(User)
            .options(selectinload(User.skills))
            .where(User.id == int(user_id))
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()
    except Exception:
        return None